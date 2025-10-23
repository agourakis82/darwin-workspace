# Guia de Solução de Problemas do DARWIN Backend

Este guia fornece soluções para problemas comuns encontrados ao iniciar e executar o backend do DARWIN.

## Problemas de Inicialização

### 1. Erro: `SyntaxError: 'await' outside async function`

**Sintoma**: O backend falha ao iniciar com o erro `SyntaxError: 'await' outside async function`.

**Causa**: Este erro ocorre quando há uma chamada `await` fora de uma função assíncrona (`async def`).

**Solução**:
1. Verifique o arquivo `app/main.py` ou `app/fixed_main.py` para identificar chamadas `await` fora de funções assíncronas.
2. Certifique-se de que todas as chamadas `await` estão dentro de funções declaradas com `async def`.
3. Se necessário, use o backend minimalista (`start_minimal_backend.sh`) que já tem esse problema corrigido.

### 2. Erro: `SyntaxError: 'return' outside function`

**Sintoma**: O backend falha ao iniciar com o erro `SyntaxError: 'return' outside function`.

**Causa**: Este erro ocorre quando há uma instrução `return` fora de uma função.

**Solução**:
1. Verifique o arquivo `app/main.py` para identificar instruções `return` fora de funções.
2. Corrija a indentação para garantir que todas as instruções `return` estejam dentro de funções.
3. Se necessário, use o backend minimalista (`start_minimal_backend.sh`) que já tem esse problema corrigido.

### 3. Erro: `Address already in use`

**Sintoma**: O backend falha ao iniciar com o erro `Address already in use`.

**Causa**: A porta que o backend está tentando usar já está sendo utilizada por outro processo.

**Solução**:
1. Verifique se há outro processo usando a porta 8090:
   ```bash
   lsof -i :8090
   ```
2. Encerre o processo que está usando a porta:
   ```bash
   kill -9 <PID>
   ```
3. Alternativamente, modifique o script de inicialização para usar outra porta:
   ```bash
   uvicorn app.fixed_main:app --host 0.0.0.0 --port 8091 --log-level info
   ```

### 4. Erro: `ModuleNotFoundError: No module named 'chromadb'`

**Sintoma**: O backend falha ao iniciar com o erro `ModuleNotFoundError: No module named 'chromadb'`.

**Causa**: A biblioteca ChromaDB não está instalada.

**Solução**:
1. Instale a biblioteca ChromaDB:
   ```bash
   pip install chromadb
   ```
2. Verifique se todas as dependências estão instaladas:
   ```bash
   pip install -r requirements.txt
   ```

## Problemas de ChromaDB

### 1. Erro: `Failed to connect to ChromaDB`

**Sintoma**: O backend inicia, mas o endpoint `/health` mostra `chromadb: failed`.

**Causa**: O ChromaDB não está rodando ou está inacessível.

**Solução**:
1. Verifique se o ChromaDB está rodando:
   ```bash
   curl http://localhost:8001/api/v1/heartbeat
   ```
2. Se não estiver rodando, inicie o ChromaDB:
   ```bash
   cd darwin/infra/docker-compose
   docker-compose -f docker-compose.local.yml up -d chroma
   ```
3. Verifique se as variáveis de ambiente `CHROMA_HOST` e `CHROMA_PORT` estão configuradas corretamente.

### 2. Erro: `Connection refused` ao tentar acessar o ChromaDB

**Sintoma**: O backend falha ao se conectar ao ChromaDB com o erro `Connection refused`.

**Causa**: O ChromaDB não está rodando ou está em uma porta/host diferente.

**Solução**:
1. Verifique se o contêiner Docker do ChromaDB está rodando:
   ```bash
   docker ps | grep chroma
   ```
2. Se não estiver rodando, inicie o contêiner:
   ```bash
   cd darwin/infra/docker-compose
   docker-compose -f docker-compose.local.yml up -d chroma
   ```
3. Verifique se o ChromaDB está acessível:
   ```bash
   curl http://localhost:8001/api/v1/heartbeat
   ```

## Problemas de Cache Python

### 1. Erro: Mudanças no código não são refletidas

**Sintoma**: Você fez alterações no código, mas elas não são refletidas quando o backend é reiniciado.

**Causa**: O Python está usando arquivos `.pyc` em cache.

**Solução**:
1. Limpe o cache Python:
   ```bash
   find . -name "*.pyc" -delete
   find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
   ```
2. Reinicie o backend.

### 2. Erro: `ImportError: cannot import name` após alterações

**Sintoma**: Após alterar um módulo, você recebe um erro `ImportError: cannot import name`.

**Causa**: O Python está usando uma versão em cache do módulo.

**Solução**:
1. Limpe o cache Python:
   ```bash
   find . -name "*.pyc" -delete
   find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
   ```
2. Reinicie o backend.

## Problemas de Endpoints

### 1. Erro: `401 Unauthorized` ao acessar endpoints

**Sintoma**: Você recebe um erro `401 Unauthorized` ao tentar acessar endpoints.

**Causa**: Você não está fornecendo o token de autenticação correto.

**Solução**:
1. Certifique-se de incluir o cabeçalho de autorização:
   ```bash
   curl -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" http://localhost:8090/api/v1/mcp/memories
   ```
2. Verifique se o token está correto: `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`.

### 2. Erro: `404 Not Found` ao acessar endpoints

**Sintoma**: Você recebe um erro `404 Not Found` ao tentar acessar endpoints.

**Causa**: O endpoint não existe ou o caminho está incorreto.

**Solução**:
1. Verifique a documentação da API em `http://localhost:8090/docs` para ver os endpoints disponíveis.
2. Certifique-se de usar o caminho correto, incluindo o prefixo `/api/v1/`.
3. Verifique se o router correspondente está registrado no aplicativo FastAPI.

## Problemas de Dependências

### 1. Erro: `ImportError: No module named 'networkx'`

**Sintoma**: O backend falha ao iniciar com o erro `ImportError: No module named 'networkx'`.

**Causa**: A biblioteca NetworkX não está instalada.

**Solução**:
1. Instale a biblioteca NetworkX:
   ```bash
   pip install networkx
   ```
2. Instale todas as dependências necessárias para KEC 2.0:
   ```bash
   pip install networkx scipy numpy matplotlib porespy graphriccicurvature pot
   ```

### 2. Erro: `ImportError: No module named 'scipy'`

**Sintoma**: O backend falha ao iniciar com o erro `ImportError: No module named 'scipy'`.

**Causa**: A biblioteca SciPy não está instalada.

**Solução**:
1. Instale a biblioteca SciPy:
   ```bash
   pip install scipy
   ```
2. Instale todas as dependências necessárias para validação científica:
   ```bash
   pip install scipy pandas numpy statsmodels
   ```

## Problemas de Ambiente

### 1. Erro: `Python version mismatch`

**Sintoma**: O backend falha com erros relacionados à versão do Python.

**Causa**: O código foi desenvolvido para uma versão específica do Python.

**Solução**:
1. Verifique a versão do Python que está usando:
   ```bash
   python --version
   ```
2. Certifique-se de usar Python 3.10 ou superior:
   ```bash
   # Se você tiver pyenv
   pyenv install 3.10.0
   pyenv local 3.10.0
   
   # Ou use um ambiente virtual
   python3.10 -m venv venv
   source venv/bin/activate
   ```

### 2. Erro: `Docker command not found`

**Sintoma**: O script de inicialização falha com o erro `Docker command not found`.

**Causa**: Docker não está instalado ou não está no PATH.

**Solução**:
1. Instale o Docker:
   ```bash
   # Ubuntu/Debian
   sudo apt-get update
   sudo apt-get install docker.io docker-compose
   
   # Fedora/CentOS
   sudo dnf install docker docker-compose
   ```
2. Inicie o serviço Docker:
   ```bash
   sudo systemctl start docker
   sudo systemctl enable docker
   ```
3. Adicione seu usuário ao grupo Docker:
   ```bash
   sudo usermod -aG docker $USER
   ```
4. Faça logout e login novamente para aplicar as alterações de grupo.

## Solução de Problemas Avançados

### 1. Depuração do Backend

Se você estiver enfrentando problemas complexos, pode ser útil iniciar o backend em modo de depuração:

```bash
cd darwin/backend/kec_unified_api
export CHROMA_HOST=localhost
export CHROMA_PORT=8001
export PYTHONPATH=$PYTHONPATH:$(pwd)
python -m pdb -c continue -m uvicorn app.fixed_main:app --host 0.0.0.0 --port 8090 --log-level debug
```

### 2. Verificação de Logs

Os logs podem fornecer informações valiosas sobre problemas:

```bash
# Logs do backend
cd darwin/backend
tail -f backend.log

# Logs do Docker
docker logs -f chroma
```

### 3. Reinicialização Completa

Se você estiver enfrentando problemas persistentes, pode ser útil reiniciar tudo do zero:

```bash
# Parar todos os contêineres
docker-compose -f darwin/infra/docker-compose/docker-compose.local.yml down

# Limpar cache Python
find darwin/backend -name "*.pyc" -delete
find darwin/backend -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true

# Reiniciar tudo
cd darwin/infra/docker-compose
docker-compose -f docker-compose.local.yml up -d chroma
cd ../../backend
./start_fixed_backend.sh
```

## Contato e Suporte

Se você continuar enfrentando problemas após tentar as soluções acima, entre em contato com a equipe de suporte:

- **Email**: support@darwin.com
- **GitHub**: [Abra uma issue](https://github.com/yourusername/kec-biomaterials-scaffolds/issues)
- **Documentação**: Consulte a [documentação completa](docs/README.md) para mais informações.



