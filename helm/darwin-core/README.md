# Darwin Core Helm Chart

## Instalação

### Desenvolvimento

```bash
helm install darwin-dev ./helm/darwin-core \
  -f ./helm/darwin-core/values-dev.yaml \
  --namespace darwin \
  --create-namespace
```

### Produção

```bash
helm install darwin-prod ./helm/darwin-core \
  -f ./helm/darwin-core/values-prod.yaml \
  --namespace darwin \
  --create-namespace \
  --set secrets.openaiApiKey="sk-..." \
  --set secrets.darwinApiToken="secure-token"
```

## Atualização

```bash
helm upgrade darwin-prod ./helm/darwin-core \
  -f ./helm/darwin-core/values-prod.yaml \
  --namespace darwin
```

## Desinstalação

```bash
helm uninstall darwin-prod --namespace darwin
```

## Valores Customizados

Ver `values.yaml`, `values-dev.yaml` e `values-prod.yaml`.

