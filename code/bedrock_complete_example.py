"""
Sistema RAG Completo com Amazon Bedrock + LanceDB
Exemplo pronto para produção com todas as features
"""

import os
import boto3
import json
import lancedb
import numpy as np
from datetime import datetime
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor
import gradio as gr
from pathlib import Path

# ============================================
# CONFIGURAÇÃO AWS
# ============================================

# Usar região da instância EC2
AWS_REGION = boto3.Session().region_name or 'us-east-1'

# Modelos disponíveis no Bedrock
BEDROCK_MODELS = {
    'claude_sonnet': 'anthropic.claude-3-sonnet-20240229-v1:0',
    'claude_haiku': 'anthropic.claude-3-haiku-20240307-v1:0',
    'titan_embed': 'amazon.titan-embed-text-v1',
    'titan_embed_v2': 'amazon.titan-embed-text-v2:0',  # 1024 ou 256 dims
    'cohere_embed': 'cohere.embed-multilingual-v3'
}

# ============================================
# CLASSE PRINCIPAL - BEDROCK CLIENT
# ============================================

class BedrockClient:
    """Cliente unificado para todos os serviços Bedrock"""
    
    def __init__(self, region: str = AWS_REGION):
        """Inicializa clientes AWS"""
        self.region = region
        
        # Cliente Bedrock Runtime
        self.bedrock_runtime = boto3.client(
            service_name='bedrock-runtime',
            region_name=region
        )
        
        # Cliente Bedrock (para listar modelos)
        self.bedrock = boto3.client(
            service_name='bedrock',
            region_name=region
        )
        
        # Verificar modelos disponíveis
        self._check_model_access()
    
    def _check_model_access(self):
        """Verifica quais modelos estão habilitados"""
        try:
            response = self.bedrock.list_foundation_models()
            available = [m['modelId'] for m in response['modelSummaries']]
            
            print("✅ Modelos Bedrock disponíveis:")
            for model_key, model_id in BEDROCK_MODELS.items():
                if model_id in available:
                    print(f"   • {model_key}: {model_id}")
            
        except Exception as e:
            print(f"⚠️ Erro ao verificar modelos: {e}")
            print("   Certifique-se de habilitar os modelos no Console AWS")
    
    # ========================================
    # CLAUDE CHAT
    # ========================================
    
    def chat_claude(
        self,
        message: str,
        history: List[Dict] = None,
        model: str = 'claude_sonnet',
        max_tokens: int = 2048,
        temperature: float = 0.7,
        stream: bool = False
    ) -> str:
        """
        Chat com Claude via Bedrock
        
        Args:
            message: Mensagem do usuário
            history: Histórico de conversas
            model: 'claude_sonnet' ou 'claude_haiku'
            max_tokens: Máximo de tokens na resposta
            temperature: Criatividade (0-1)
            stream: Se deve fazer streaming
        """
        
        # Preparar mensagens
        messages = history.copy() if history else []
        messages.append({"role": "user", "content": message})
        
        # Body para Claude no Bedrock
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": messages,
            "system": "Você é um assistente útil que responde em português do Brasil."
        }
        
        model_id = BEDROCK_MODELS.get(model, BEDROCK_MODELS['claude_haiku'])
        
        try:
            if stream:
                # Streaming response
                response = self.bedrock_runtime.invoke_model_with_response_stream(
                    modelId=model_id,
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
                        yield text  # Para interface em tempo real
                
                return full_response
            
            else:
                # Resposta normal
                response = self.bedrock_runtime.invoke_model(
                    modelId=model_id,
                    contentType='application/json',
                    accept='application/json',
                    body=json.dumps(body)
                )
                
                response_body = json.loads(response['body'].read())
                return response_body['content'][0]['text']
        
        except Exception as e:
            return f"❌ Erro Claude: {str(e)}"
    
    # ========================================
    # EMBEDDINGS
    # ========================================
    
    def generate_embedding(
        self,
        text: str,
        model: str = 'titan_embed',
        dimensions: Optional[int] = None
    ) -> List[float]:
        """
        Gera embedding para um texto
        
        Args:
            text: Texto para gerar embedding
            model: 'titan_embed', 'titan_embed_v2', ou 'cohere_embed'
            dimensions: Para Titan v2, pode ser 256, 512 ou 1024
        """
        
        model_id = BEDROCK_MODELS.get(model, BEDROCK_MODELS['titan_embed'])
        
        try:
            if 'titan' in model:
                # Amazon Titan Embeddings
                body = {"inputText": text}
                
                # Titan v2 suporta múltiplas dimensões
                if model == 'titan_embed_v2' and dimensions:
                    body["dimensions"] = dimensions
                    body["normalize"] = True
                
                response = self.bedrock_runtime.invoke_model(
                    modelId=model_id,
                    contentType='application/json',
                    accept='application/json',
                    body=json.dumps(body)
                )
                
                response_body = json.loads(response['body'].read())
                return response_body['embedding']
            
            elif 'cohere' in model:
                # Cohere Embeddings
                body = {
                    "texts": [text],
                    "input_type": "search_document"
                }
                
                response = self.bedrock_runtime.invoke_model(
                    modelId=model_id,
                    contentType='application/json',
                    accept='application/json',
                    body=json.dumps(body)
                )
                
                response_body = json.loads(response['body'].read())
                return response_body['embeddings'][0]
            
        except Exception as e:
            print(f"❌ Erro embedding: {e}")
            # Retorna vetor zero em caso de erro
            return [0.0] * (dimensions or 1536)
    
    def generate_embeddings_batch(
        self,
        texts: List[str],
        model: str = 'titan_embed',
        batch_size: int = 25
    ) -> List[List[float]]:
        """
        Gera embeddings em batch (paralelizado)
        """
        embeddings = []
        
        # Processar em batches para não sobrecarregar
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            with ThreadPoolExecutor(max_workers=5) as executor:
                batch_embeddings = list(executor.map(
                    lambda t: self.generate_embedding(t, model),
                    batch
                ))
            
            embeddings.extend(batch_embeddings)
            print(f"   Processados {len(embeddings)}/{len(texts)} embeddings")
        
        return embeddings

# ============================================
# SISTEMA RAG COMPLETO
# ============================================

class BedrockRAGSystem:
    """Sistema RAG completo usando Bedrock + LanceDB"""
    
    def __init__(
        self,
        db_path: str = './lancedb_data',
        embedding_model: str = 'titan_embed',
        chat_model: str = 'claude_sonnet'
    ):
        """
        Inicializa sistema RAG
        
        Args:
            db_path: Caminho para o LanceDB
            embedding_model: Modelo para embeddings
            chat_model: Modelo para chat
        """
        
        # Cliente Bedrock
        self.bedrock = BedrockClient()
        
        # Configurações
        self.embedding_model = embedding_model
        self.chat_model = chat_model
        self.db_path = db_path
        
        # Dimensões do embedding
        self.embedding_dims = self._get_embedding_dims()
        
        # Conectar LanceDB
        self._connect_lancedb()
        
        # Cache de embeddings
        self.embedding_cache = {}
    
    def _get_embedding_dims(self) -> int:
        """Retorna dimensões do modelo de embedding"""
        dims_map = {
            'titan_embed': 1536,
            'titan_embed_v2': 1024,  # default
            'cohere_embed': 1024
        }
        return dims_map.get(self.embedding_model, 1536)
    
    def _connect_lancedb(self):
        """Conecta ou cria database LanceDB"""
        try:
            self.db = lancedb.connect(self.db_path)
            
            # Tentar abrir tabela existente
            try:
                self.table = self.db.open_table("documents")
                count = self.table.count_rows()
                print(f"✅ LanceDB conectado: {count} documentos")
            except:
                # Criar nova tabela
                self._create_table()
                
        except Exception as e:
            print(f"❌ Erro LanceDB: {e}")
            raise
    
    def _create_table(self):
        """Cria tabela no LanceDB com schema"""
        print("📦 Criando nova tabela no LanceDB...")
        
        # Criar com um documento dummy
        dummy_data = [{
            "id": "dummy",
            "text": "Documento inicial",
            "embedding": [0.0] * self.embedding_dims,
            "source": "system",
            "title": "Initial",
            "metadata": json.dumps({}),
            "created_at": datetime.now().isoformat()
        }]
        
        self.table = self.db.create_table(
            "documents",
            data=dummy_data
        )
        
        print("✅ Tabela criada com sucesso")
    
    # ========================================
    # ADICIONAR DOCUMENTOS
    # ========================================
    
    def add_document(
        self,
        text: str,
        source: str = "unknown",
        title: str = "",
        metadata: Dict = None
    ) -> str:
        """Adiciona documento ao LanceDB"""
        
        # Gerar ID único
        doc_id = f"doc_{datetime.now().timestamp()}"
        
        # Gerar embedding
        print(f"🔄 Gerando embedding para: {title or doc_id}")
        
        # Cache de embeddings
        cache_key = hash(text[:100])
        if cache_key in self.embedding_cache:
            embedding = self.embedding_cache[cache_key]
        else:
            embedding = self.bedrock.generate_embedding(
                text,
                model=self.embedding_model
            )
            self.embedding_cache[cache_key] = embedding
        
        # Preparar documento
        document = {
            "id": doc_id,
            "text": text,
            "embedding": embedding,
            "source": source,
            "title": title,
            "metadata": json.dumps(metadata or {}),
            "created_at": datetime.now().isoformat()
        }
        
        # Adicionar ao LanceDB
        self.table.add([document])
        
        print(f"✅ Documento adicionado: {doc_id}")
        return doc_id
    
    def add_documents_batch(
        self,
        documents: List[Dict],
        show_progress: bool = True
    ):
        """Adiciona múltiplos documentos em batch"""
        
        print(f"📚 Adicionando {len(documents)} documentos...")
        
        # Extrair textos
        texts = [doc.get('text', '') for doc in documents]
        
        # Gerar embeddings em batch
        embeddings = self.bedrock.generate_embeddings_batch(
            texts,
            model=self.embedding_model
        )
        
        # Preparar documentos para inserção
        batch_docs = []
        for doc, embedding in zip(documents, embeddings):
            batch_docs.append({
                "id": f"doc_{datetime.now().timestamp()}_{len(batch_docs)}",
                "text": doc.get('text', ''),
                "embedding": embedding,
                "source": doc.get('source', 'unknown'),
                "title": doc.get('title', ''),
                "metadata": json.dumps(doc.get('metadata', {})),
                "created_at": datetime.now().isoformat()
            })
        
        # Adicionar ao LanceDB
        self.table.add(batch_docs)
        
        print(f"✅ {len(batch_docs)} documentos adicionados")
    
    # ========================================
    # BUSCA E CHAT
    # ========================================
    
    def search(
        self,
        query: str,
        limit: int = 5,
        threshold: float = 0.7
    ) -> List[Dict]:
        """
        Busca semântica no LanceDB
        
        Args:
            query: Texto da busca
            limit: Número máximo de resultados
            threshold: Similaridade mínima (0-1)
        """
        
        # Gerar embedding da query
        query_embedding = self.bedrock.generate_embedding(
            query,
            model=self.embedding_model
        )
        
        # Buscar no LanceDB
        results = self.table.search(query_embedding) \
                           .metric("cosine") \
                           .limit(limit) \
                           .to_list()
        
        # Filtrar por threshold e adicionar score
        filtered_results = []
        for r in results:
            similarity = 1 - r.get('_distance', 1)
            if similarity >= threshold:
                r['similarity'] = similarity
                filtered_results.append(r)
        
        return filtered_results
    
    def chat_rag(
        self,
        question: str,
        history: List[Dict] = None,
        search_limit: int = 5,
        include_sources: bool = True
    ) -> Dict:
        """
        Chat com RAG completo
        
        Returns:
            Dict com 'answer' e 'sources'
        """
        
        # Buscar contexto
        print(f"🔍 Buscando contexto para: {question[:50]}...")
        documents = self.search(question, limit=search_limit)
        
        if not documents:
            return {
                "answer": "Desculpe, não encontrei informações relevantes sobre isso.",
                "sources": []
            }
        
        # Construir contexto
        context = "Informações relevantes encontradas:\n\n"
        sources = []
        
        for i, doc in enumerate(documents, 1):
            context += f"[Documento {i}]\n"
            context += f"Título: {doc.get('title', 'Sem título')}\n"
            context += f"Fonte: {doc.get('source', 'Desconhecida')}\n"
            context += f"Conteúdo: {doc.get('text', '')[:500]}...\n"
            context += f"Relevância: {doc.get('similarity', 0):.1%}\n\n"
            
            sources.append({
                "title": doc.get('title', 'Sem título'),
                "source": doc.get('source', 'Desconhecida'),
                "similarity": doc.get('similarity', 0)
            })
        
        # Criar prompt
        system_prompt = """Você é um assistente especializado que responde perguntas 
        baseando-se APENAS nas informações fornecidas no contexto. 
        Sempre cite as fontes quando mencionar informações específicas.
        Se a informação não estiver no contexto, diga que não tem essa informação."""
        
        user_prompt = f"""Contexto:
{context}

Pergunta: {question}

Por favor, responda baseando-se no contexto fornecido. Cite as fontes quando relevante."""
        
        # Preparar histórico
        messages = []
        if history:
            messages = history.copy()
        
        # Adicionar system prompt como primeira mensagem
        if not messages or messages[0].get('role') != 'system':
            messages.insert(0, {"role": "system", "content": system_prompt})
        
        # Obter resposta do Claude
        answer = self.bedrock.chat_claude(
            message=user_prompt,
            history=messages,
            model=self.chat_model,
            temperature=0.3  # Mais factual
        )
        
        return {
            "answer": answer,
            "sources": sources if include_sources else []
        }

# ============================================
# INTERFACE GRADIO
# ============================================

def create_gradio_interface(rag_system: BedrockRAGSystem):
    """Cria interface web com Gradio"""
    
    # CSS customizado
    custom_css = """
    .source-box {
        background: #f0f0f0;
        padding: 10px;
        margin: 5px 0;
        border-radius: 5px;
        border-left: 3px solid #4CAF50;
    }
    """
    
    def chat_function(message, history):
        """Processa mensagens do chat"""
        
        # Converter histórico do Gradio para formato esperado
        messages = []
        for human, assistant in history:
            messages.append({"role": "user", "content": human})
            messages.append({"role": "assistant", "content": assistant})
        
        # Obter resposta com RAG
        result = rag_system.chat_rag(
            question=message,
            history=messages,
            search_limit=5,
            include_sources=True
        )
        
        # Formatar resposta com fontes
        response = result['answer']
        
        if result['sources']:
            response += "\n\n---\n**📚 Fontes consultadas:**\n"
            for source in result['sources']:
                response += f"- {source['title']} "
                response += f"({source['source']}) "
                response += f"[{source['similarity']:.0%} relevância]\n"
        
        return response
    
    def add_document_ui(text, title, source):
        """Adiciona documento via interface"""
        if not text:
            return "❌ Texto não pode estar vazio"
        
        doc_id = rag_system.add_document(
            text=text,
            title=title or "Sem título",
            source=source or "Interface"
        )
        
        return f"✅ Documento adicionado com ID: {doc_id}"
    
    def search_ui(query, limit):
        """Busca documentos"""
        if not query:
            return "Digite algo para buscar"
        
        results = rag_system.search(query, limit=limit)
        
        if not results:
            return "Nenhum resultado encontrado"
        
        output = f"**Encontrados {len(results)} resultados:**\n\n"
        for i, doc in enumerate(results, 1):
            output += f"**{i}. {doc.get('title', 'Sem título')}**\n"
            output += f"   Fonte: {doc.get('source', 'Desconhecida')}\n"
            output += f"   Relevância: {doc.get('similarity', 0):.1%}\n"
            output += f"   Texto: {doc.get('text', '')[:200]}...\n\n"
        
        return output
    
    # Criar interface
    with gr.Blocks(title="RAG com Amazon Bedrock", css=custom_css) as demo:
        
        gr.Markdown("""
        # 🚀 Sistema RAG com Amazon Bedrock + LanceDB
        
        **Tecnologias:**
        - 🤖 **Claude** via Amazon Bedrock (sem API keys!)
        - 🔤 **Titan Embeddings** para busca semântica
        - 💾 **LanceDB** para armazenamento vetorial local
        - ☁️ **100% AWS Native** com IAM roles
        """)
        
        with gr.Tabs():
            # ========================================
            # Tab 1: Chat com RAG
            # ========================================
            with gr.Tab("💬 Chat"):
                chatbot = gr.ChatInterface(
                    chat_function,
                    title="",
                    examples=[
                        "O que é Amazon Bedrock?",
                        "Como funcionam embeddings?",
                        "Explique o LanceDB",
                        "Quais as vantagens de usar Bedrock?",
                        "Como configurar IAM roles?"
                    ],
                    retry_btn="🔄 Tentar Novamente",
                    undo_btn="↩️ Desfazer",
                    clear_btn="🗑️ Limpar"
                )
            
            # ========================================
            # Tab 2: Adicionar Documentos
            # ========================================
            with gr.Tab("📝 Adicionar Documentos"):
                gr.Markdown("### Adicione novos documentos ao banco de conhecimento")
                
                with gr.Row():
                    with gr.Column():
                        doc_text = gr.Textbox(
                            label="Texto do Documento",
                            placeholder="Cole ou digite o conteúdo aqui...",
                            lines=10
                        )
                        doc_title = gr.Textbox(
                            label="Título",
                            placeholder="Título do documento"
                        )
                        doc_source = gr.Textbox(
                            label="Fonte",
                            placeholder="Ex: AWS Docs, Blog, Manual"
                        )
                        add_btn = gr.Button("➕ Adicionar Documento", variant="primary")
                    
                    with gr.Column():
                        add_result = gr.Textbox(
                            label="Resultado",
                            lines=3
                        )
                
                add_btn.click(
                    add_document_ui,
                    inputs=[doc_text, doc_title, doc_source],
                    outputs=[add_result]
                )
            
            # ========================================
            # Tab 3: Buscar Documentos
            # ========================================
            with gr.Tab("🔍 Buscar"):
                gr.Markdown("### Busque documentos no banco de conhecimento")
                
                with gr.Row():
                    search_query = gr.Textbox(
                        label="Buscar por",
                        placeholder="Digite sua busca..."
                    )
                    search_limit = gr.Slider(
                        label="Número de resultados",
                        minimum=1,
                        maximum=20,
                        value=5,
                        step=1
                    )
                
                search_btn = gr.Button("🔍 Buscar", variant="primary")
                search_results = gr.Markdown()
                
                search_btn.click(
                    search_ui,
                    inputs=[search_query, search_limit],
                    outputs=[search_results]
                )
            
            # ========================================
            # Tab 4: Configurações
            # ========================================
            with gr.Tab("⚙️ Info"):
                gr.Markdown("""
                ### 📊 Informações do Sistema
                
                **Modelos Bedrock em uso:**
                - Chat: Claude 3 Sonnet
                - Embeddings: Amazon Titan
                - Região AWS: us-east-1
                
                **Banco de Dados:**
                - LanceDB local
                - Dimensões: 1536
                - Métrica: Cosine similarity
                
                **Custos estimados:**
                - Claude Sonnet: $0.003 / 1K tokens input
                - Titan Embeddings: $0.0001 / 1K tokens
                - LanceDB: Gratuito (local)
                
                **Segurança:**
                - ✅ Sem API keys no código
                - ✅ IAM roles para autenticação
                - ✅ Dados permanecem na AWS
                - ✅ Compliance total
                """)
    
    return demo

# ============================================
# MAIN - EXECUTAR APLICAÇÃO
# ============================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="RAG System with Bedrock")
    parser.add_argument("--db-path", default="./lancedb_data", help="Path to LanceDB")
    parser.add_argument("--port", type=int, default=8002, help="Port to run on")
    parser.add_argument("--share", action="store_true", help="Create public link")
    parser.add_argument("--load-sample", action="store_true", help="Load sample docs")
    
    args = parser.parse_args()
    
    print("""
    ============================================
    🚀 Sistema RAG com Amazon Bedrock + LanceDB
    ============================================
    """)
    
    # Inicializar sistema
    print("📦 Inicializando sistema RAG...")
    rag = BedrockRAGSystem(
        db_path=args.db_path,
        embedding_model='titan_embed',
        chat_model='claude_sonnet'
    )
    
    # Adicionar documentos de exemplo
    if args.load_sample:
        print("📚 Carregando documentos de exemplo...")
        
        sample_docs = [
            {
                "text": "Amazon Bedrock é um serviço totalmente gerenciado que oferece modelos de fundação de alta performance de empresas líderes em IA através de uma única API.",
                "title": "O que é Amazon Bedrock",
                "source": "AWS Documentation"
            },
            {
                "text": "Claude 3 inclui três modelos: Haiku (rápido e compacto), Sonnet (equilibrado), e Opus (mais poderoso). Todos estão disponíveis via Amazon Bedrock.",
                "title": "Modelos Claude no Bedrock",
                "source": "Anthropic Blog"
            },
            {
                "text": "LanceDB é um banco de dados vetorial open-source que roda localmente. Suporta bilhões de vetores e é escrito em Rust para máxima performance.",
                "title": "Sobre o LanceDB",
                "source": "LanceDB Docs"
            },
            {
                "text": "Amazon Titan Embeddings gera representações vetoriais de alta qualidade para texto. Suporta 25+ idiomas e tem dimensões de 1536 (v1) ou configurável (v2).",
                "title": "Titan Embeddings",
                "source": "AWS AI Blog"
            },
            {
                "text": "O uso de IAM roles elimina a necessidade de gerenciar API keys. O EC2 assume o role automaticamente e obtém credenciais temporárias seguras.",
                "title": "Segurança com IAM Roles",
                "source": "AWS Security Best Practices"
            }
        ]
        
        rag.add_documents_batch(sample_docs)
        print(f"✅ {len(sample_docs)} documentos de exemplo adicionados")
    
    # Criar e lançar interface
    print(f"\n🌐 Iniciando interface na porta {args.port}...")
    demo = create_gradio_interface(rag)
    
    demo.launch(
        server_name="0.0.0.0",
        server_port=args.port,
        share=args.share,
        show_error=True
    )
