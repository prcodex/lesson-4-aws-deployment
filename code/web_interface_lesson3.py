"""
Interface Web para o Chatbot com Memória Perfeita
Para rodar no AWS com Gradio
"""

import gradio as gr
import os
import sys
from pathlib import Path

# Adicionar o diretório ao path
sys.path.append(str(Path(__file__).parent))

# Importar o chatbot
from context_aware_chatbot import ContextAwareChatbot

# ============================================
# CONFIGURAÇÃO
# ============================================
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
if not ANTHROPIC_API_KEY or ANTHROPIC_API_KEY == "sua-chave-aqui":
    print("⚠️  AVISO: Configure ANTHROPIC_API_KEY no ambiente!")

# ============================================
# INTERFACE GRADIO
# ============================================

def create_interface():
    """Cria a interface web com Gradio"""
    
    # CSS customizado
    custom_css = """
    .gradio-container {
        font-family: 'Inter', sans-serif;
    }
    .user-info {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin-bottom: 20px;
    }
    .memory-stats {
        background: #f7f7f7;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
    """
    
    # Estado global para manter o bot entre requisições
    bot_instances = {}
    
    def get_or_create_bot(user_id):
        """Obtém ou cria uma instância do bot para o usuário"""
        if not user_id:
            user_id = "default_user"
        
        if user_id not in bot_instances:
            bot_instances[user_id] = ContextAwareChatbot(user_id)
        
        return bot_instances[user_id]
    
    def chat_function(message, history, user_id):
        """Processa mensagens do chat"""
        if not message:
            return "", history
        
        # Obter ou criar bot
        bot = get_or_create_bot(user_id)
        
        # Processar comandos especiais
        if message.startswith("/"):
            response = bot.handle_special_commands(message)
            if response:
                history.append([message, response])
                return "", history
        
        # Processar mensagem normal
        try:
            response = bot.send_message(message)
            history.append([message, response])
        except Exception as e:
            response = f"❌ Erro: {str(e)}"
            history.append([message, response])
        
        return "", history
    
    def get_stats(user_id):
        """Obtém estatísticas do usuário"""
        if not user_id:
            return "Digite seu ID para ver estatísticas"
        
        try:
            bot = get_or_create_bot(user_id)
            _, tokens = bot.build_context()
            
            stats = f"""📊 **Estatísticas da Memória**
            
**Usuário:** {user_id}
**Conversas no histórico:** {len(bot.conversation_history)}
**Mensagens na sessão atual:** {len(bot.current_session)}
**Tokens em uso:** {tokens:,} / {bot.context_builder.max_tokens:,}
**Uso de memória:** {(tokens / bot.context_builder.max_tokens * 100):.1f}%
            """
            
            if bot.user_profile.get("name"):
                stats += f"\n**Nome detectado:** {bot.user_profile['name']}"
            
            if bot.user_profile.get("learning_topics"):
                topics = ", ".join(bot.user_profile["learning_topics"][-3:])
                stats += f"\n**Aprendendo:** {topics}"
            
            return stats
            
        except Exception as e:
            return f"Erro ao obter estatísticas: {e}"
    
    def save_conversation(user_id):
        """Salva a conversa atual"""
        try:
            bot = get_or_create_bot(user_id)
            bot.save_current_session()
            return "✅ Conversa salva com sucesso!"
        except Exception as e:
            return f"❌ Erro ao salvar: {e}"
    
    def clear_history(user_id):
        """Limpa o histórico do usuário"""
        try:
            if user_id in bot_instances:
                bot = bot_instances[user_id]
                bot.conversation_history = []
                bot.current_session = []
                bot.memory.clear_all()
                del bot_instances[user_id]
            return [], "🗑️ Histórico limpo com sucesso!"
        except Exception as e:
            return [], f"❌ Erro: {e}"
    
    # Criar interface
    with gr.Blocks(title="Chatbot com Memória Perfeita", css=custom_css) as demo:
        
        # Header
        gr.Markdown("""
        # 🧠 Chatbot com Memória Perfeita
        
        Este chatbot **nunca esquece** suas conversas! Ele mantém contexto completo
        entre sessões e pode lembrar de tudo que vocês já conversaram.
        
        **Comandos especiais:**
        - `/historico` - Ver resumo do histórico
        - `/buscar [termo]` - Buscar em conversas antigas
        - `/contexto` - Ver uso de memória
        - `/exportar` - Exportar conversas
        - `/ajuda` - Ver todos os comandos
        """)
        
        with gr.Row():
            # Coluna principal - Chat
            with gr.Column(scale=2):
                # User ID input
                user_id_input = gr.Textbox(
                    label="👤 Seu ID (único para cada usuário)",
                    placeholder="Digite seu nome ou ID único",
                    value="usuario_demo"
                )
                
                # Chat interface
                chatbot = gr.Chatbot(
                    label="Conversa",
                    height=500,
                    show_label=False
                )
                
                with gr.Row():
                    msg_input = gr.Textbox(
                        label="Mensagem",
                        placeholder="Digite sua mensagem ou comando (ex: /ajuda)",
                        show_label=False,
                        scale=4
                    )
                    submit_btn = gr.Button("Enviar", variant="primary", scale=1)
                
                with gr.Row():
                    save_btn = gr.Button("💾 Salvar Conversa")
                    clear_btn = gr.Button("🗑️ Limpar Tudo", variant="stop")
            
            # Coluna lateral - Estatísticas
            with gr.Column(scale=1):
                stats_display = gr.Markdown("📊 Estatísticas aparecerão aqui")
                refresh_btn = gr.Button("🔄 Atualizar Stats")
                
                gr.Markdown("""
                ### 💡 Dicas
                
                - Use um ID único para manter suas conversas separadas
                - O bot lembra de conversas anteriores automaticamente
                - Comandos começam com `/`
                - A memória persiste entre sessões
                
                ### 🔐 Privacidade
                
                - Suas conversas são salvas localmente
                - Use IDs diferentes para contextos diferentes
                - Você pode limpar tudo a qualquer momento
                """)
        
        # Event handlers
        msg_input.submit(
            chat_function,
            inputs=[msg_input, chatbot, user_id_input],
            outputs=[msg_input, chatbot]
        )
        
        submit_btn.click(
            chat_function,
            inputs=[msg_input, chatbot, user_id_input],
            outputs=[msg_input, chatbot]
        )
        
        refresh_btn.click(
            get_stats,
            inputs=[user_id_input],
            outputs=[stats_display]
        )
        
        save_btn.click(
            save_conversation,
            inputs=[user_id_input],
            outputs=[gr.Textbox(visible=False)]  # Dummy output for notification
        ).then(
            lambda: gr.Info("Conversa salva com sucesso!"),
            inputs=[],
            outputs=[]
        )
        
        clear_btn.click(
            clear_history,
            inputs=[user_id_input],
            outputs=[chatbot, stats_display]
        )
        
        # Auto-refresh stats on load
        demo.load(
            get_stats,
            inputs=[user_id_input],
            outputs=[stats_display]
        )
        
        # Update stats after each message
        chatbot.change(
            get_stats,
            inputs=[user_id_input],
            outputs=[stats_display]
        )
    
    return demo


# ============================================
# MAIN
# ============================================
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Web Interface for Memory Chatbot")
    parser.add_argument("--port", type=int, default=8003, help="Port to run on")
    parser.add_argument("--share", action="store_true", help="Create public link")
    
    args = parser.parse_args()
    
    print(f"""
    ============================================
    🧠 Chatbot com Memória Perfeita - Interface Web
    ============================================
    
    Iniciando servidor na porta {args.port}...
    
    Acesse:
    - Local: http://localhost:{args.port}
    - Rede: http://SEU-IP:{args.port}
    """)
    
    # Criar e lançar interface
    demo = create_interface()
    demo.launch(
        server_name="0.0.0.0",  # Escuta em todas as interfaces
        server_port=args.port,
        share=args.share,
        show_error=True
    )
