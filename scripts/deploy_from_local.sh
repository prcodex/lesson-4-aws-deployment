#!/bin/bash

# ============================================
# SCRIPT PARA DEPLOY DO SEU COMPUTADOR LOCAL
# Envia os projetos para o servidor AWS
# ============================================

# Configurações (EDITE ESTAS VARIÁVEIS)
AWS_IP="SEU-IP-PUBLICO-AQUI"
KEY_PATH="~/Downloads/chatbot-key.pem"
REMOTE_USER="ubuntu"

# Cores
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo "🚀 Iniciando deploy para AWS..."
echo "================================"

# Verificar se a chave existe
if [ ! -f "$KEY_PATH" ]; then
    echo -e "${RED}❌ Arquivo de chave não encontrado: $KEY_PATH${NC}"
    echo "Por favor, ajuste o caminho da chave no script"
    exit 1
fi

# Ajustar permissões da chave
chmod 400 $KEY_PATH

# Função para fazer upload
upload_project() {
    local PROJECT_NAME=$1
    local GITHUB_URL=$2
    
    echo -e "\n${GREEN}📦 Fazendo deploy de: $PROJECT_NAME${NC}"
    
    # Verificar se o projeto existe localmente
    if [ -d "./$PROJECT_NAME" ]; then
        echo "Enviando projeto local..."
        rsync -avz -e "ssh -i $KEY_PATH" \
            --exclude 'venv' \
            --exclude '__pycache__' \
            --exclude '*.pyc' \
            --exclude '.git' \
            --exclude 'conversations' \
            --exclude '*.db' \
            ./$PROJECT_NAME/ $REMOTE_USER@$AWS_IP:~/chatbots/$PROJECT_NAME/
    else
        echo "Projeto não encontrado localmente, clonando do GitHub no servidor..."
        ssh -i $KEY_PATH $REMOTE_USER@$AWS_IP "cd ~/chatbots && git clone $GITHUB_URL"
    fi
}

# Upload dos projetos
upload_project "how-to-talk-to-an-llm" "https://github.com/prcodex/how-to-talk-to-an-llm.git"
upload_project "learning-lesson-2-rag" "https://github.com/prcodex/learning-lesson-2-rag.git"
upload_project "lesson-3-context-aware-chatbot" "https://github.com/prcodex/lesson-3-context-aware-chatbot.git"

# Enviar scripts de configuração
echo -e "\n${GREEN}📜 Enviando scripts de configuração...${NC}"
scp -i $KEY_PATH setup_aws_server.sh $REMOTE_USER@$AWS_IP:~/

# Executar setup no servidor
echo -e "\n${GREEN}🔧 Executando configuração no servidor...${NC}"
ssh -i $KEY_PATH $REMOTE_USER@$AWS_IP "chmod +x ~/setup_aws_server.sh && ~/setup_aws_server.sh"

# Instruções finais
echo ""
echo "================================"
echo -e "${GREEN}✅ Deploy concluído!${NC}"
echo "================================"
echo ""
echo "📋 PRÓXIMOS PASSOS:"
echo ""
echo "1. Conecte ao servidor:"
echo "   ssh -i $KEY_PATH $REMOTE_USER@$AWS_IP"
echo ""
echo "2. Configure as API keys:"
echo "   nano ~/.env"
echo ""
echo "3. Inicie os serviços:"
echo "   pm2 start ~/chatbots/ecosystem.config.js"
echo ""
echo "4. Acesse os chatbots:"
echo "   http://$AWS_IP/basic/"
echo "   http://$AWS_IP/rag/"
echo "   http://$AWS_IP/memory/"
echo ""
