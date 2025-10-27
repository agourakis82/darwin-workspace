#!/bin/bash
# Darwin K8s Redeploy - Cloudflare Tunnel Setup
#
# Configura Cloudflare Tunnel para expor darwin.agourakis.med.br

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}☁️  Darwin Cloudflare Tunnel Setup${NC}"
echo ""

DOMAIN="darwin.agourakis.med.br"
TUNNEL_NAME="darwin"
NAMESPACE="darwin"
SERVICE="darwin-core"
PORT="8000"

# Verificar se cloudflared está instalado
if ! command -v cloudflared &>/dev/null; then
    echo -e "${YELLOW}⚠️  cloudflared não encontrado${NC}"
    echo ""
    echo "Instalar cloudflared:"
    echo "  - Linux: https://github.com/cloudflare/cloudflared/releases"
    echo "  - macOS: brew install cloudflared"
    echo "  - Debian/Ubuntu: wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb"
    echo "              sudo dpkg -i cloudflared-linux-amd64.deb"
    echo ""
    exit 1
fi

echo -e "${GREEN}✓${NC} cloudflared instalado: $(cloudflared --version | head -1)"

# Login no Cloudflare (se não logado)
echo ""
echo "🔐 Verificando login Cloudflare..."
if ! cloudflared tunnel list &>/dev/null; then
    echo "Fazendo login..."
    cloudflared tunnel login
fi

echo -e "${GREEN}✓${NC} Cloudflare login OK"

# Verificar se tunnel já existe
echo ""
echo "🔍 Verificando tunnel existente..."
if cloudflared tunnel info ${TUNNEL_NAME} &>/dev/null; then
    echo -e "${YELLOW}⚠${NC} Tunnel '${TUNNEL_NAME}' já existe"
    read -p "Deletar e recriar? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cloudflared tunnel delete ${TUNNEL_NAME}
        echo -e "${GREEN}✓${NC} Tunnel antigo deletado"
    else
        echo "Usando tunnel existente"
    fi
else
    echo "Tunnel não existe, criando..."
fi

# Criar tunnel
echo ""
echo "🚇 Criando Cloudflare Tunnel..."
cloudflared tunnel create ${TUNNEL_NAME}

# Obter tunnel UUID
TUNNEL_UUID=$(cloudflared tunnel info ${TUNNEL_NAME} -o json | jq -r '.id')
echo -e "${GREEN}✓${NC} Tunnel criado: ${TUNNEL_UUID}"

# Configurar DNS
echo ""
echo "🌐 Configurando DNS..."
cloudflared tunnel route dns ${TUNNEL_NAME} ${DOMAIN}
echo -e "${GREEN}✓${NC} DNS configurado: ${DOMAIN} -> tunnel"

# Opção de deploy
echo ""
echo "Escolha o método de deploy:"
echo "  1) Sidecar no pod Darwin (recomendado - tudo em K8s)"
echo "  2) Standalone no host (simples, fora do K8s)"
echo ""
read -p "Opção (1 ou 2): " -n 1 -r
echo ""

if [[ $REPLY == "1" ]]; then
    # ========================================
    # OPÇÃO 1: SIDECAR
    # ========================================
    echo -e "${BLUE}📦 Deploy como sidecar no K8s${NC}"
    
    # Obter credenciais do tunnel
    TUNNEL_CREDS_FILE="${HOME}/.cloudflared/${TUNNEL_UUID}.json"
    
    if [ ! -f "$TUNNEL_CREDS_FILE" ]; then
        echo -e "${RED}❌ Arquivo de credenciais não encontrado: ${TUNNEL_CREDS_FILE}${NC}"
        exit 1
    fi
    
    # Criar secret no K8s com credenciais do tunnel
    echo "Criando secret cloudflare-tunnel-credentials..."
    kubectl create secret generic cloudflare-tunnel-credentials \
      --from-file=credentials.json="${TUNNEL_CREDS_FILE}" \
      -n ${NAMESPACE} \
      --dry-run=client -o yaml | kubectl apply -f -
    
    echo -e "${GREEN}✓${NC} Secret criado"
    
    # Criar ConfigMap com tunnel config
    echo "Criando ConfigMap cloudflare-tunnel-config..."
    cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: ConfigMap
metadata:
  name: cloudflare-tunnel-config
  namespace: ${NAMESPACE}
data:
  config.yaml: |
    tunnel: ${TUNNEL_UUID}
    credentials-file: /etc/cloudflared/creds/credentials.json
    
    ingress:
    - hostname: ${DOMAIN}
      service: http://localhost:${PORT}
    - service: http_status:404
EOF
    
    echo -e "${GREEN}✓${NC} ConfigMap criado"
    
    # Patch deployment para adicionar sidecar
    echo ""
    echo "⚠️  Agora você precisa adicionar o sidecar cloudflared manualmente no deployment:"
    echo ""
    echo "kubectl edit deployment ${SERVICE} -n ${NAMESPACE}"
    echo ""
    echo "E adicionar este container:"
    echo ""
    cat <<'EOF'
      - name: cloudflared
        image: cloudflare/cloudflared:latest
        args:
        - tunnel
        - --config
        - /etc/cloudflared/config/config.yaml
        - run
        volumeMounts:
        - name: tunnel-config
          mountPath: /etc/cloudflared/config
          readOnly: true
        - name: tunnel-credentials
          mountPath: /etc/cloudflared/creds
          readOnly: true
    volumes:
    - name: tunnel-config
      configMap:
        name: cloudflare-tunnel-config
    - name: tunnel-credentials
      secret:
        secretName: cloudflare-tunnel-credentials
EOF
    echo ""
    echo "Ou aplique o manifesto: k8s/darwin-core/cloudflared-sidecar-patch.yaml"
    
else
    # ========================================
    # OPÇÃO 2: STANDALONE
    # ========================================
    echo -e "${BLUE}🖥️  Deploy standalone no host${NC}"
    
    # Criar config file
    CONFIG_FILE="${HOME}/.cloudflared/config.yml"
    mkdir -p "$(dirname ${CONFIG_FILE})"
    
    # Obter ClusterIP do service
    SERVICE_IP=$(kubectl get svc ${SERVICE} -n ${NAMESPACE} -o jsonpath='{.spec.clusterIP}')
    
    cat > ${CONFIG_FILE} <<EOF
tunnel: ${TUNNEL_UUID}
credentials-file: ${HOME}/.cloudflared/${TUNNEL_UUID}.json

ingress:
- hostname: ${DOMAIN}
  service: http://${SERVICE_IP}:${PORT}
- service: http_status:404
EOF
    
    echo -e "${GREEN}✓${NC} Config criado: ${CONFIG_FILE}"
    
    # Criar systemd service (Linux) ou launchd (macOS)
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo ""
        echo "Criando systemd service..."
        sudo tee /etc/systemd/system/cloudflared-darwin.service > /dev/null <<EOF
[Unit]
Description=Cloudflare Tunnel for Darwin
After=network.target

[Service]
Type=simple
User=${USER}
ExecStart=$(which cloudflared) tunnel --config ${CONFIG_FILE} run ${TUNNEL_NAME}
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
        
        sudo systemctl daemon-reload
        sudo systemctl enable cloudflared-darwin
        sudo systemctl start cloudflared-darwin
        
        echo -e "${GREEN}✓${NC} Systemd service criado e iniciado"
        echo ""
        echo "Comandos úteis:"
        echo "  sudo systemctl status cloudflared-darwin"
        echo "  sudo systemctl restart cloudflared-darwin"
        echo "  sudo journalctl -u cloudflared-darwin -f"
    else
        echo ""
        echo "Para iniciar manualmente:"
        echo "  cloudflared tunnel --config ${CONFIG_FILE} run ${TUNNEL_NAME}"
        echo ""
        echo "Ou em background:"
        echo "  nohup cloudflared tunnel --config ${CONFIG_FILE} run ${TUNNEL_NAME} > /tmp/cloudflared.log 2>&1 &"
    fi
fi

# Resumo
echo ""
echo -e "${GREEN}✅ Cloudflare Tunnel configurado!${NC}"
echo ""
echo "🌐 Domínio: https://${DOMAIN}"
echo "🚇 Tunnel: ${TUNNEL_NAME} (${TUNNEL_UUID})"
echo ""
echo "Testar:"
echo "  curl https://${DOMAIN}/health"
echo "  open https://${DOMAIN}/docs"
echo ""
echo "Ver status do tunnel:"
echo "  cloudflared tunnel info ${TUNNEL_NAME}"
echo "  cloudflared tunnel list"

