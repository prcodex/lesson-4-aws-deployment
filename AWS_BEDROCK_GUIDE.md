# 🚀 Guia Avançado: Amazon Bedrock com LanceDB

## 📚 Use Claude e Embeddings NATIVOS da AWS + LanceDB Local

### 🎯 Por Que Usar Amazon Bedrock?

**Vantagens sobre APIs externas:**
- ✅ **Sem API Keys** - Usa IAM roles da AWS
- ✅ **Billing unificado** - Tudo na fatura AWS
- ✅ **Mais seguro** - Dados não saem da AWS
- ✅ **Compliance** - HIPAA, SOC, ISO
- ✅ **Baixa latência** - Servidores na sua região
- ✅ **Sem rate limits** - Escalabilidade AWS

---

## 1. Ativar Amazon Bedrock

### 📝 Passo 1.1: Habilitar Modelos

```bash
# No Console AWS:

1. Busque: "Amazon Bedrock"
2. Clique: "Model access" (menu lateral)
3. Clique: "Manage model access"
4. Marque os modelos:
   ✅ Claude 3 Sonnet (Anthropic)
   ✅ Claude 3 Haiku (Anthropic)  
   ✅ Titan Embeddings G1 - Text (Amazon)
   ✅ Cohere Embed (opcional)
5. Clique: "Request model access"
6. Aguarde aprovação (geralmente instantâneo)
```

### 🔑 Passo 1.2: Configurar IAM Role

```bash
# Adicione esta política ao role EC2:

{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream",
        "bedrock:ListFoundationModels"
      ],
      "Resource": "*"
    }
  ]
}
```

---

## 2. Código Python - Claude via Bedrock

### 📦 Passo 2.1: Instalar SDK

```bash
# No servidor EC2:
source ~/chatbots/venv/bin/activate
pip install boto3 awscli
pip install langchain langchain-aws  # Opcional, facilita muito!
```

### 🐍 Passo 2.2: Claude com Bedrock (Substitui Anthropic API)

```python
"""
claude_bedrock.py - Claude usando Amazon Bedrock
Substitui completamente a Anthropic API
"""

import boto3
import json
from typing import List, Dict

class ClaudeBedrockChat:
    """Chatbot usando Claude via Amazon Bedrock"""
    
    def __init__(self, region='us-east-1'):
        """Inicializa cliente Bedrock"""
        self.bedrock = boto3.client(
            service_name='bedrock-runtime',
            region_name=region
        )
        
        # Modelos disponíveis no Bedrock
        self.models = {
            'sonnet': 'anthropic.claude-3-sonnet-20240229-v1:0',
            'haiku': 'anthropic.claude-3-haiku-20240307-v1:0',
            'opus': 'anthropic.claude-3-opus-20240229-v1:0'  # Se disponível
        }
        
        self.current_model = self.models['sonnet']
        self.conversation_history = []
    
    def send_message(self, message: str, use_history: bool = True) -> str:
        """
        Envia mensagem para Claude via Bedrock
        
        IMPORTANTE: Formato é diferente da API Anthropic!
        """
        
        # Construir mensagens
        messages = []
        if use_history and self.conversation_history:
            messages = self.conversation_history.copy()
        
        messages.append({
            "role": "user",
            "content": message
        })
        
        # Formato específico do Bedrock para Claude
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 2048,
            "temperature": 0.7,
            "messages": messages,
            "system": "Você é um assistente útil que responde em português."
        }
        
        try:
            # Chamar Bedrock
            response = self.bedrock.invoke_model(
                modelId=self.current_model,
                contentType='application/json',
                accept='application/json',
                body=json.dumps(body)
            )
            
            # Parse da resposta
            response_body = json.loads(response['body'].read())
            assistant_message = response_body['content'][0]['text']
            
            # Salvar no histórico
            if use_history:
                self.conversation_history.append({
                    "role": "user",
                    "content": message
                })
                self.conversation_history.append({
                    "role": "assistant", 
                    "content": assistant_message
                })
            
            return assistant_message
            
        except Exception as e:
            return f"Erro Bedrock: {str(e)}"
    
    def stream_message(self, message: str) -> str:
        """
        Streaming de resposta (mais rápido para o usuário)
        """
        messages = [{"role": "user", "content": message}]
        
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 2048,
            "messages": messages
        }
        
        try:
            # Streaming response
            response = self.bedrock.invoke_model_with_response_stream(
                modelId=self.current_model,
                contentType='application/json',
                accept='application/json',
                body=json.dumps(body)
            )
            
            full_response = ""
            for event in response['body']:
                chunk = json.loads(event['chunk']['bytes'])
                if chunk['type'] == 'content_block_delta':
                    text = chunk['delta'].get('text', '')
                    full_response += text
                    print(text, end='', flush=True)  # Mostra em tempo real
            
            return full_response
            
        except Exception as e:
            return f"Erro streaming: {str(e)}"
```

---

## 3. Embeddings com Amazon Bedrock

### 🔄 Passo 3.1: Titan Embeddings (Substitui OpenAI)

```python
"""
embeddings_bedrock.py - Embeddings usando Amazon Titan
Substitui OpenAI embeddings completamente
"""

import boto3
import json
import numpy as np
from typing import List, Union

class TitanEmbeddings:
    """Gera embeddings usando Amazon Titan"""
    
    def __init__(self, region='us-east-1'):
        """Inicializa cliente Bedrock"""
        self.bedrock = boto3.client(
            service_name='bedrock-runtime',
            region_name=region
        )
        
        # Modelo Titan para embeddings
        self.model_id = 'amazon.titan-embed-text-v1'
        
        # Dimensões: Titan = 1536 (mesmo que OpenAI!)
        self.dimensions = 1536
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Gera embedding para um texto
        
        COMPATÍVEL com OpenAI embeddings!
        Mesma dimensão (1536), pode substituir direto
        """
        
        # Preparar request
        body = {
            "inputText": text
        }
        
        try:
            # Chamar Bedrock
            response = self.bedrock.invoke_model(
                modelId=self.model_id,
                contentType='application/json',
                accept='application/json',
                body=json.dumps(body)
            )
            
            # Parse da resposta
            response_body = json.loads(response['body'].read())
            embedding = response_body['embedding']
            
            return embedding
            
        except Exception as e:
            print(f"Erro ao gerar embedding: {e}")
            # Retorna vetor zero em caso de erro
            return [0.0] * self.dimensions
    
    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Gera embeddings em batch (mais eficiente)
        
        Nota: Titan não tem batch nativo, mas podemos paralelizar
        """
        from concurrent.futures import ThreadPoolExecutor
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            embeddings = list(executor.map(self.generate_embedding, texts))
        
        return embeddings

class CohereEmbeddings:
    """
    Alternativa: Cohere Embeddings via Bedrock
    Melhor para busca semântica multilíngue
    """
    
    def __init__(self, region='us-east-1'):
        self.bedrock = boto3.client(
            service_name='bedrock-runtime',
            region_name=region
        )
        self.model_id = 'cohere.embed-multilingual-v3'
        self.dimensions = 1024  # Cohere usa 1024
    
    def generate_embedding(self, text: str, input_type='search_document') -> List[float]:
        """
        Gera embedding com Cohere
        
        input_type: 'search_document' ou 'search_query'
        """
        
        body = {
            "texts": [text],
            "input_type": input_type
        }
        
        try:
            response = self.bedrock.invoke_model(
                modelId=self.model_id,
                contentType='application/json',
                accept='application/json',
                body=json.dumps(body)
            )
            
            response_body = json.loads(response['body'].read())
            embedding = response_body['embeddings'][0]
            
            return embedding
            
        except Exception as e:
            print(f"Erro Cohere: {e}")
            return [0.0] * self.dimensions
```

---

## 4. Integração com LanceDB

### 💾 Passo 4.1: RAG Completo com Bedrock + LanceDB

```python
"""
rag_bedrock_lancedb.py - Sistema RAG completo
Claude + Titan Embeddings + LanceDB
"""

import lancedb
import numpy as np
from typing import List, Dict, Any

class BedrockRAGSystem:
    """RAG usando serviços nativos AWS + LanceDB local"""
    
    def __init__(self, db_path='./lancedb_articles'):
        """Inicializa sistema RAG"""
        
        # Bedrock para LLM e Embeddings
        self.claude = ClaudeBedrockChat()
        self.embeddings = TitanEmbeddings()
        
        # LanceDB local
        self.db = lancedb.connect(db_path)
        
        # Verificar se tabela existe
        try:
            self.table = self.db.open_table("documents")
            print(f"✅ Conectado ao LanceDB: {db_path}")
        except:
            print("⚠️ Tabela não existe. Criando...")
            self.create_table()
    
    def create_table(self):
        """Cria tabela no LanceDB"""
        
        # Schema compatível com embeddings Titan
        schema = {
            "id": "string",
            "text": "string",
            "embedding": f"vector[{self.embeddings.dimensions}]",
            "metadata": "string",
            "source": "string",
            "created_at": "timestamp"
        }
        
        # Criar tabela vazia
        self.table = self.db.create_table(
            "documents",
            data=[],  # Vazia inicialmente
            schema=schema
        )
        print("✅ Tabela criada no LanceDB")
    
    def add_document(self, text: str, metadata: Dict = None):
        """Adiciona documento ao LanceDB"""
        
        # Gerar embedding com Titan
        embedding = self.embeddings.generate_embedding(text)
        
        # Preparar documento
        doc = {
            "id": str(hash(text)),
            "text": text,
            "embedding": embedding,
            "metadata": json.dumps(metadata or {}),
            "source": metadata.get("source", "unknown"),
            "created_at": datetime.now()
        }
        
        # Adicionar ao LanceDB
        self.table.add([doc])
        print(f"✅ Documento adicionado: {doc['id']}")
    
    def search(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Busca semântica no LanceDB
        """
        
        # Gerar embedding da query com Titan
        query_embedding = self.embeddings.generate_embedding(query)
        
        # Buscar no LanceDB
        results = self.table.search(query_embedding) \
                           .metric("cosine") \
                           .limit(limit) \
                           .to_list()
        
        # Adicionar score de similaridade
        for r in results:
            r['similarity'] = 1 - r.get('_distance', 0)
        
        return results
    
    def chat(self, question: str) -> str:
        """
        Chat com RAG completo
        1. Busca contexto no LanceDB
        2. Envia para Claude via Bedrock
        """
        
        print(f"🔍 Buscando contexto para: {question}")
        
        # Buscar documentos relevantes
        docs = self.search(question, limit=5)
        
        # Construir contexto
        context = "Contexto relevante:\n\n"
        for i, doc in enumerate(docs, 1):
            context += f"[Doc {i}] (Similaridade: {doc['similarity']:.2%})\n"
            context += f"{doc['text']}\n"
            context += f"Fonte: {doc['source']}\n\n"
        
        # Criar prompt
        prompt = f"""Com base no contexto fornecido, responda a pergunta.
        
{context}

Pergunta: {question}

Resposta (cite as fontes quando relevante):"""
        
        # Enviar para Claude via Bedrock
        response = self.claude.send_message(prompt)
        
        return response

# ========================================
# EXEMPLO DE USO COMPLETO
# ========================================

if __name__ == "__main__":
    # Inicializar sistema
    rag = BedrockRAGSystem('./meu_lancedb')
    
    # Adicionar alguns documentos de exemplo
    rag.add_document(
        "O Amazon Bedrock é um serviço gerenciado que oferece modelos de IA.",
        {"source": "AWS Docs", "topic": "Bedrock"}
    )
    
    rag.add_document(
        "Claude 3 está disponível no Bedrock com modelos Haiku, Sonnet e Opus.",
        {"source": "AWS Blog", "topic": "Claude"}
    )
    
    rag.add_document(
        "LanceDB é um banco de dados vetorial open-source escrito em Rust.",
        {"source": "LanceDB Docs", "topic": "Database"}
    )
    
    # Fazer uma pergunta
    resposta = rag.chat("O que é Amazon Bedrock e quais modelos oferece?")
    print(f"\n🤖 Resposta: {resposta}")
```

---

## 5. Custos Comparados

### 💰 Bedrock vs APIs Diretas

| Serviço | Bedrock | API Direta |
|---------|---------|------------|
| **Claude Sonnet** | $0.003/1K input | $0.003/1K input |
| **Claude Haiku** | $0.00025/1K input | $0.00025/1K input |
| **Titan Embeddings** | $0.0001/1K tokens | - |
| **OpenAI Embeddings** | - | $0.0001/1K tokens |
| **Cohere Embeddings** | $0.0001/1K tokens | $0.0001/1K tokens |

**Vantagem Bedrock**: Preços similares mas sem gerenciar API keys!

---

## 6. Script de Migração

### 🔄 Migrar de APIs Externas para Bedrock

```python
"""
migrate_to_bedrock.py - Migra código existente para Bedrock
"""

import os
import sys

def migrate_anthropic_to_bedrock(file_path):
    """Migra código Anthropic para Bedrock"""
    
    with open(file_path, 'r') as f:
        code = f.read()
    
    # Substituições
    replacements = [
        # Imports
        ("from anthropic import Anthropic", 
         "import boto3\nimport json"),
        
        # Cliente
        ("Anthropic(api_key=", 
         "boto3.client('bedrock-runtime', region_name="),
        
        # Chamada do modelo
        ("client.messages.create(",
         "bedrock.invoke_model("),
        
        # Modelo
        ("model=CLAUDE_MODEL",
         "modelId='anthropic.claude-3-sonnet-20240229-v1:0'"),
    ]
    
    for old, new in replacements:
        code = code.replace(old, new)
    
    # Salvar arquivo migrado
    new_path = file_path.replace('.py', '_bedrock.py')
    with open(new_path, 'w') as f:
        f.write(code)
    
    print(f"✅ Migrado: {new_path}")

def migrate_openai_to_titan(file_path):
    """Migra OpenAI embeddings para Titan"""
    
    with open(file_path, 'r') as f:
        code = f.read()
    
    replacements = [
        ("from openai import OpenAI",
         "import boto3\nimport json"),
        
        ("client.embeddings.create(",
         "bedrock.invoke_model("),
        
        ("model='text-embedding-3-small'",
         "modelId='amazon.titan-embed-text-v1'"),
    ]
    
    for old, new in replacements:
        code = code.replace(old, new)
    
    new_path = file_path.replace('.py', '_titan.py')
    with open(new_path, 'w') as f:
        f.write(code)
    
    print(f"✅ Migrado: {new_path}")

# Executar migrações
if __name__ == "__main__":
    # Migrar todos os arquivos
    for root, dirs, files in os.walk("~/chatbots"):
        for file in files:
            if file.endswith('.py'):
                path = os.path.join(root, file)
                if 'anthropic' in open(path).read():
                    migrate_anthropic_to_bedrock(path)
                if 'openai' in open(path).read():
                    migrate_openai_to_titan(path)
```

---

## 7. Configuração no EC2

### 🖥️ Setup Completo no Servidor

```bash
# 1. Configurar AWS CLI com role
aws configure set region us-east-1

# 2. Testar acesso ao Bedrock
aws bedrock list-foundation-models --query 'modelSummaries[?modelId==`anthropic.claude-3-sonnet-20240229-v1:0`]'

# 3. Instalar dependências
source ~/chatbots/venv/bin/activate
pip install boto3 langchain langchain-aws lancedb

# 4. Criar script de teste
cat > test_bedrock.py << 'EOF'
import boto3
import json

bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

# Testar Claude
body = {
    "anthropic_version": "bedrock-2023-05-31",
    "max_tokens": 100,
    "messages": [{"role": "user", "content": "Olá!"}]
}

response = bedrock.invoke_model(
    modelId='anthropic.claude-3-haiku-20240307-v1:0',
    contentType='application/json',
    accept='application/json',
    body=json.dumps(body)
)

print(json.loads(response['body'].read()))
EOF

python test_bedrock.py
```

---

## 8. Vantagens da Arquitetura

### ✅ Por que Bedrock + LanceDB é MELHOR:

1. **Segurança Total**
   - Sem API keys no código
   - IAM roles gerenciam tudo
   - Dados nunca saem da AWS

2. **Custo Otimizado**
   - Billing unificado AWS
   - Free tier do Bedrock
   - LanceDB é gratuito

3. **Performance**
   - Bedrock na mesma região = baixa latência
   - LanceDB local = busca instantânea
   - Sem rate limits

4. **Compliance**
   - HIPAA, SOC 2, ISO 27001
   - Dados em conformidade
   - Auditoria AWS CloudTrail

5. **Escalabilidade**
   - Auto-scaling com AWS
   - Bedrock escala automaticamente
   - LanceDB suporta bilhões de vetores

---

## 9. Exemplo Completo - Chatbot Lesson 2 com Bedrock

```python
"""
lesson2_rag_bedrock.py - RAG completo com AWS nativo
"""

import gradio as gr
from rag_bedrock_lancedb import BedrockRAGSystem

# Inicializar sistema
rag = BedrockRAGSystem('./lancedb_articles')

def chat_function(message, history):
    """Interface Gradio"""
    response = rag.chat(message)
    return response

# Interface web
interface = gr.ChatInterface(
    chat_function,
    title="RAG com Amazon Bedrock + LanceDB",
    description="Claude via Bedrock, Titan Embeddings, LanceDB local",
    examples=[
        "O que é Amazon Bedrock?",
        "Como funcionam embeddings?",
        "Explique LanceDB"
    ]
)

if __name__ == "__main__":
    interface.launch(
        server_name="0.0.0.0",
        server_port=8002,
        share=False
    )
```

---

## 🎯 Resumo: Migração Completa

### Antes (APIs Externas):
```python
# ❌ Precisa gerenciar API keys
client = Anthropic(api_key="sk-ant-...")
openai = OpenAI(api_key="sk-...")
```

### Depois (AWS Bedrock):
```python
# ✅ Usa IAM role automaticamente
bedrock = boto3.client('bedrock-runtime')
# Sem API keys! 🎉
```

### LanceDB continua igual:
```python
# ✅ LanceDB local, sem mudanças
db = lancedb.connect('./lancedb_articles')
```

---

## 📚 Recursos Adicionais

- [Amazon Bedrock Docs](https://docs.aws.amazon.com/bedrock/)
- [Bedrock Pricing](https://aws.amazon.com/bedrock/pricing/)
- [LanceDB Documentation](https://lancedb.github.io/lancedb/)
- [Boto3 Bedrock Examples](https://github.com/aws-samples/amazon-bedrock-samples)

---

## 🚀 Próximos Passos

1. **Ativar Bedrock** no Console AWS
2. **Atualizar IAM Role** do EC2
3. **Instalar boto3** no servidor
4. **Migrar código** usando scripts acima
5. **Testar** com exemplos fornecidos
6. **Remover API keys** do código!

---

**🎉 Parabéns! Agora você tem IA 100% nativa AWS com LanceDB local!**

Sem API keys, mais seguro, mesma performance, melhor custo! 🚀
