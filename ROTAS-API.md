# 🔌 Rotas da API - Sistema de Reconhecimento Facial

Documentação das rotas que o frontend Next.js deve utilizar para se comunicar com o backend Flask.

## 🌐 URL Base do Servidor

```
http://127.0.0.1:5000
```

**Para produção, altere para a URL do seu servidor.**

---

## 📡 Rotas Disponíveis

### 1. **POST** `/analise`

Analisa uma imagem e verifica se o rosto está cadastrado no sistema.

**URL Completa:**
```
POST http://127.0.0.1:5000/analise
```

**Headers:**
```
Content-Type: application/json
```

**Body (JSON):**
```json
{
  "imagem": "iVBORw0KGgoAAAANSUhEUgAA..."
}
```

**Exemplo de Requisição (JavaScript/TypeScript):**
```javascript
const response = await fetch('http://127.0.0.1:5000/analise', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    imagem: imagemBase64 // String Base64 da imagem (sem prefixo data:image/...)
  })
});

const data = await response.json();
```

**Resposta de Sucesso (200):**
```json
{
  "acesso": true,
  "nome": "João Silva",
  "similaridade": 0.85,
  "mensagem": "Acesso liberado"
}
```

**Resposta de Acesso Negado (200):**
```json
{
  "acesso": false,
  "nome": "Desconhecido",
  "similaridade": 0.25,
  "mensagem": "Acesso negado"
}
```

**Resposta de Erro (400):**
```json
{
  "erro": "Imagem não enviada"
}
```

---

### 2. **POST** `/cadastro`

Cadastra uma nova pessoa no sistema com nome e imagem.

**URL Completa:**
```
POST http://127.0.0.1:5000/cadastro
```

**Headers:**
```
Content-Type: application/json
```

**Body (JSON):**
```json
{
  "nome": "João Silva",
  "imagem": "iVBORw0KGgoAAAANSUhEUgAA..."
}
```

**Exemplo de Requisição (JavaScript/TypeScript):**
```javascript
const response = await fetch('http://127.0.0.1:5000/cadastro', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    nome: "João Silva",
    imagem: imagemBase64 // String Base64 da imagem (sem prefixo data:image/...)
  })
});

const data = await response.json();
```

**Resposta de Sucesso (201):**
```json
{
  "mensagem": "João Silva cadastrado com sucesso!"
}
```

**Resposta de Erro (400):**
```json
{
  "erro": "Nome e imagem são obrigatórios"
}
```

ou

```json
{
  "erro": "Nenhum rosto detectado"
}
```

---

### 3. **GET** `/`

Verifica se o servidor está ativo e respondendo.

**URL Completa:**
```
GET http://127.0.0.1:5000/
```

**Exemplo de Requisição (JavaScript/TypeScript):**
```javascript
const response = await fetch('http://127.0.0.1:5000/');
const text = await response.text();
// Retorna: "Servidor de reconhecimento facial ativo!"
```

**Resposta de Sucesso (200):**
```
Servidor de reconhecimento facial ativo!
```

---

## 📝 Notas Importantes

### Formato da Imagem Base64

- A imagem deve ser enviada como **string Base64 pura** (sem o prefixo `data:image/jpeg;base64,`)
- Se você usar `FileReader.readAsDataURL()`, remova o prefixo antes de enviar:

```javascript
// Exemplo de conversão de File para Base64
const file = event.target.files[0];
const reader = new FileReader();

reader.onloadend = () => {
  const base64String = reader.result;
  // Remove o prefixo data:image/...;base64,
  const base64Puro = base64String.split(',')[1];
  
  // Agora pode enviar base64Puro para a API
  enviarParaAPI(base64Puro);
};

reader.readAsDataURL(file);
```

### Exemplo Completo de Uso no Next.js

```typescript
// app/api/reconhecimento/route.ts ou componente
'use client';

async function analisarRosto(imagemBase64: string) {
  try {
    const response = await fetch('http://127.0.0.1:5000/analise', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        imagem: imagemBase64
      })
    });

    if (!response.ok) {
      throw new Error('Erro ao processar requisição');
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Erro:', error);
    throw error;
  }
}

async function cadastrarRosto(nome: string, imagemBase64: string) {
  try {
    const response = await fetch('http://127.0.0.1:5000/cadastro', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        nome: nome,
        imagem: imagemBase64
      })
    });

    if (!response.ok) {
      throw new Error('Erro ao processar requisição');
    }

    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Erro:', error);
    throw error;
  }
}
```

### CORS

O servidor Flask está configurado com CORS habilitado, permitindo requisições de qualquer origem. Isso permite que seu frontend Next.js se comunique com o backend sem problemas de CORS.

### Threshold de Similaridade

O sistema usa um threshold de **0.35 (35%)** para determinar se um rosto é reconhecido. Valores acima de 0.35 são considerados como acesso liberado.

---

## 🚀 Resumo das Rotas

| Método | Rota | Descrição | Body JSON |
|--------|------|-----------|-----------|
| POST | `/analise` | Analisa rosto na imagem | `{"imagem": "base64"}` |
| POST | `/cadastro` | Cadastra nova pessoa | `{"nome": "string", "imagem": "base64"}` |
| GET | `/` | Verifica se servidor está ativo | - |

---

## ⚠️ Importante

Certifique-se de que:
1. O servidor Flask está rodando na porta 5000
2. A imagem Base64 está no formato correto (sem prefixo data:image)
3. O JSON está sendo enviado corretamente no body da requisição
4. Os headers `Content-Type: application/json` estão presentes

