# 🔑 Autenticar GitHub CLI e Tornar Repositório Privado

## ⏱️ Tempo: 2 minutos

---

## 🚀 PASSO A PASSO

### 1️⃣ Abrir Terminal (WSL)

Você já está no terminal correto!

### 2️⃣ Executar Comando de Login

```bash
gh auth login
```

### 3️⃣ Responder as Perguntas

O `gh` vai fazer algumas perguntas:

**Pergunta 1:** "What account do you want to log into?"
```
> GitHub.com
```

**Pergunta 2:** "What is your preferred protocol for Git operations?"
```
> HTTPS
```

**Pergunta 3:** "Authenticate Git with your GitHub credentials?"
```
> Yes
```

**Pergunta 4:** "How would you like to authenticate GitHub CLI?"
```
> Login with a web browser
```

### 4️⃣ Copiar o Código

O `gh` vai mostrar um código de 8 caracteres, algo como:
```
! First copy your one-time code: ABCD-1234
Press Enter to open github.com in your browser...
```

**Copie este código!**

### 5️⃣ Abrir Navegador

Pressione **Enter** e o navegador abrirá automaticamente em:
```
https://github.com/login/device
```

Se não abrir, abra manualmente esta URL.

### 6️⃣ Colar o Código

- Cole o código de 8 caracteres
- Clique em "Continue"
- Clique em "Authorize github"

### 7️⃣ Confirmar Sucesso

Volte ao terminal. Você verá:
```
✓ Authentication complete.
✓ Logged in as agourakis82
```

---

## 🔒 TORNAR REPOSITÓRIO PRIVADO

Agora execute:

```bash
gh repo edit agourakis82/kec-biomaterials-scaffolds --visibility private
```

Você verá:
```
✓ Edited repository agourakis82/kec-biomaterials-scaffolds
```

---

## ✅ VERIFICAR

```bash
gh repo view agourakis82/kec-biomaterials-scaffolds --json visibility
```

Deve mostrar:
```json
{
  "visibility": "PRIVATE"
}
```

---

## 🎉 PRONTO!

Repositório agora está **PRIVADO** e protegido!

---

## 🔄 ALTERNATIVA: Via Web

Se preferir não usar terminal:

1. Abra: https://github.com/agourakis82/kec-biomaterials-scaffolds/settings
2. Scroll até "Danger Zone"
3. "Change visibility" → "Make private"
4. Digite o nome do repo
5. Confirme

---

## 📞 Problemas?

Se der erro:
1. Tente logout: `gh auth logout`
2. Login novamente: `gh auth login`
3. Use a opção "Paste an authentication token"
4. Gere token em: https://github.com/settings/tokens
   - Permissions: `repo` (full control)

---

**Depois de autenticar, me avise que eu executo o comando para tornar privado!**
