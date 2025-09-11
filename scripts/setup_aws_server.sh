#!/bin/bash

# ============================================
# SCRIPT COMPLETO DE SETUP DO SERVIDOR AWS
# Executa TUDO que você precisa no servidor Ubuntu
# ============================================

echo "🚀 Iniciando configuração completa do servidor AWS..."
echo "=================================================="

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Função para imprimir com cor
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# ============================================
# 1. ATUALIZAR SISTEMA
# ============================================
print_status "Atualizando sistema..."
sudo apt update && sudo apt upgrade -y

# ============================================
# 2. INSTALAR DEPENDÊNCIAS BÁSICAS
# ============================================
print_status "Instalando dependências básicas..."
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    curl \
    wget \
    build-essential \
    python3-dev \
    nginx \
    certbot \
    python3-certbot-nginx \
    postgresql-client \
    redis-tools \
    htop \
    tree \
    unzip

# ============================================
# 3. INSTALAR NODE.JS E PM2
# ============================================
print_status "Instalando Node.js..."
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

print_status "Instalando PM2..."
sudo npm install -g pm2

# ============================================
# 4. INSTALAR AWS CLI
# ============================================
print_status "Instalando AWS CLI..."
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
rm -rf awscliv2.zip aws/

# ============================================
# 5. CRIAR ESTRUTURA DE PASTAS
# ============================================
print_status "Criando estrutura de pastas..."
mkdir -p ~/chatbots
mkdir -p ~/chatbots/logs
mkdir -p ~/chatbots/databases
mkdir -p ~/chatbots/backups
mkdir -p ~/chatbots/configs

# ============================================
# 6. CRIAR AMBIENTE VIRTUAL PYTHON
# ============================================
print_status "Criando ambiente virtual Python..."
cd ~/chatbots
python3 -m venv venv
source venv/bin/activate

# Atualizar pip
pip install --upgrade pip

# ============================================
# 7. INSTALAR BIBLIOTECAS PYTHON ESSENCIAIS
# ============================================
print_status "Instalando bibliotecas Python essenciais..."
pip install \
    anthropic \
    openai \
    gradio \
    tiktoken \
    python-dotenv \
    lancedb \
    numpy \
    pandas \
    boto3 \
    psycopg2-binary \
    redis \
    fastapi \
    uvicorn \
    requests \
    beautifulsoup4 \
    matplotlib \
    seaborn \
    rich

# ============================================
# 8. CONFIGURAR VARIÁVEIS DE AMBIENTE
# ============================================
print_status "Configurando variáveis de ambiente..."
cat > ~/.env << 'EOF'
# API Keys (substitua pelos valores reais)
export ANTHROPIC_API_KEY="sk-ant-sua-chave-aqui"
export OPENAI_API_KEY="sk-sua-chave-openai"

# AWS Configuration
export AWS_DEFAULT_REGION="us-east-1"
export AWS_ACCOUNT_ID="sua-conta-aws"

# Database
export DATABASE_URL="postgresql://user:pass@localhost/chatbots"
export REDIS_URL="redis://localhost:6379"

# Application
export ENVIRONMENT="production"
export DEBUG="false"
export SECRET_KEY="gere-uma-chave-secreta-forte-aqui"

# Paths
export CHATBOTS_HOME="/home/ubuntu/chatbots"
export LOGS_PATH="/home/ubuntu/chatbots/logs"
export DATA_PATH="/home/ubuntu/chatbots/databases"
EOF

# Adicionar ao bashrc
echo "source ~/.env" >> ~/.bashrc

print_warning "IMPORTANTE: Edite ~/.env e adicione suas API keys reais!"

# ============================================
# 9. CLONAR REPOSITÓRIOS
# ============================================
print_status "Clonando repositórios dos projetos..."
cd ~/chatbots

# Lesson 1 - Chatbot Básico
git clone https://github.com/prcodex/how-to-talk-to-an-llm.git

# Lesson 2 - Sistema RAG
git clone https://github.com/prcodex/learning-lesson-2-rag.git

# Lesson 3 - Memória Perfeita
git clone https://github.com/prcodex/lesson-3-context-aware-chatbot.git

# ============================================
# 10. INSTALAR DEPENDÊNCIAS DOS PROJETOS
# ============================================
print_status "Instalando dependências dos projetos..."

# Ativar ambiente virtual
source ~/chatbots/venv/bin/activate

# Lesson 1
cd ~/chatbots/how-to-talk-to-an-llm
pip install -r requirements.txt

# Lesson 2
cd ~/chatbots/learning-lesson-2-rag
pip install -r requirements.txt

# Lesson 3
cd ~/chatbots/lesson-3-context-aware-chatbot
pip install -r requirements.txt

# ============================================
# 11. CONFIGURAR NGINX
# ============================================
print_status "Configurando Nginx..."
sudo tee /etc/nginx/sites-available/chatbots > /dev/null << 'EOF'
server {
    listen 80;
    server_name _;

    # Chatbot Básico
    location /basic/ {
        proxy_pass http://localhost:8001/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Sistema RAG
    location /rag/ {
        proxy_pass http://localhost:8002/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # Memória Perfeita
    location /memory/ {
        proxy_pass http://localhost:8003/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # Status Page
    location / {
        root /var/www/html;
        index index.html;
    }
}
EOF

# Ativar site
sudo ln -sf /etc/nginx/sites-available/chatbots /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Testar configuração
sudo nginx -t

# Reiniciar Nginx
sudo systemctl restart nginx

# ============================================
# 12. CONFIGURAR FIREWALL
# ============================================
print_status "Configurando firewall..."
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw allow 8001:8010/tcp # Aplicações
sudo ufw --force enable

# ============================================
# 13. CRIAR SCRIPTS DE INICIALIZAÇÃO
# ============================================
print_status "Criando scripts de inicialização..."

# Script para Lesson 1
cat > ~/chatbots/start_lesson1.sh << 'EOF'
#!/bin/bash
source ~/chatbots/venv/bin/activate
source ~/.env
cd ~/chatbots/how-to-talk-to-an-llm
python3 claude_chat.py --web --port 8001
EOF

# Script para Lesson 2
cat > ~/chatbots/start_lesson2.sh << 'EOF'
#!/bin/bash
source ~/chatbots/venv/bin/activate
source ~/.env
cd ~/chatbots/learning-lesson-2-rag
python3 chatbot.py --web --port 8002
EOF

# Script para Lesson 3
cat > ~/chatbots/start_lesson3.sh << 'EOF'
#!/bin/bash
source ~/chatbots/venv/bin/activate
source ~/.env
cd ~/chatbots/lesson-3-context-aware-chatbot
python3 context_aware_chatbot.py --web --port 8003
EOF

# Tornar executáveis
chmod +x ~/chatbots/start_lesson*.sh

# ============================================
# 14. CONFIGURAR PM2
# ============================================
print_status "Configurando PM2..."

# Criar ecosystem file
cat > ~/chatbots/ecosystem.config.js << 'EOF'
module.exports = {
  apps: [
    {
      name: 'chatbot-basic',
      script: '/home/ubuntu/chatbots/start_lesson1.sh',
      interpreter: '/bin/bash',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '500M',
      env: {
        NODE_ENV: 'production'
      }
    },
    {
      name: 'rag-system',
      script: '/home/ubuntu/chatbots/start_lesson2.sh',
      interpreter: '/bin/bash',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '500M'
    },
    {
      name: 'memory-chatbot',
      script: '/home/ubuntu/chatbots/start_lesson3.sh',
      interpreter: '/bin/bash',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '500M'
    }
  ]
};
EOF

# ============================================
# 15. CRIAR PÁGINA DE STATUS
# ============================================
print_status "Criando página de status..."
sudo mkdir -p /var/www/html
sudo tee /var/www/html/index.html > /dev/null << 'EOF'
<!DOCTYPE html>
<html>
<head>
    <title>AI Chatbots na AWS</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 50px;
            text-align: center;
        }
        h1 { font-size: 3em; margin-bottom: 30px; }
        .container {
            max-width: 800px;
            margin: 0 auto;
        }
        .card {
            background: rgba(255,255,255,0.1);
            border-radius: 10px;
            padding: 30px;
            margin: 20px 0;
            backdrop-filter: blur(10px);
        }
        .button {
            display: inline-block;
            padding: 15px 30px;
            margin: 10px;
            background: white;
            color: #667eea;
            text-decoration: none;
            border-radius: 5px;
            font-weight: bold;
            transition: transform 0.3s;
        }
        .button:hover {
            transform: scale(1.05);
        }
        .status {
            display: inline-block;
            width: 10px;
            height: 10px;
            background: #4caf50;
            border-radius: 50%;
            margin-right: 10px;
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.5; }
            100% { opacity: 1; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 AI Chatbots na AWS</h1>
        
        <div class="card">
            <h2><span class="status"></span>Lesson 1: Chatbot Básico</h2>
            <p>Converse com Claude de forma simples e direta</p>
            <a href="/basic/" class="button">Acessar</a>
        </div>
        
        <div class="card">
            <h2><span class="status"></span>Lesson 2: Sistema RAG</h2>
            <p>Chatbot com busca vetorial e contexto de documentos</p>
            <a href="/rag/" class="button">Acessar</a>
        </div>
        
        <div class="card">
            <h2><span class="status"></span>Lesson 3: Memória Perfeita</h2>
            <p>Chatbot que nunca esquece suas conversas</p>
            <a href="/memory/" class="button">Acessar</a>
        </div>
        
        <div class="card" style="margin-top: 50px;">
            <h3>Status do Sistema</h3>
            <p>Todos os serviços operacionais</p>
            <p style="font-size: 0.9em; opacity: 0.8;">
                Última atualização: <span id="time"></span>
            </p>
        </div>
    </div>
    
    <script>
        document.getElementById('time').textContent = new Date().toLocaleString('pt-BR');
        setInterval(() => {
            document.getElementById('time').textContent = new Date().toLocaleString('pt-BR');
        }, 1000);
    </script>
</body>
</html>
EOF

# ============================================
# 16. CRIAR SCRIPT DE BACKUP
# ============================================
print_status "Criando script de backup..."
cat > ~/chatbots/backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/home/ubuntu/chatbots/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/backup_$TIMESTAMP.tar.gz"

# Criar backup
tar -czf $BACKUP_FILE \
    ~/chatbots/*/conversations/ \
    ~/chatbots/databases/ \
    ~/.env

# Upload para S3 (se configurado)
if command -v aws &> /dev/null; then
    aws s3 cp $BACKUP_FILE s3://meu-bucket-backup/
fi

# Manter apenas últimos 7 backups locais
find $BACKUP_DIR -name "backup_*.tar.gz" -mtime +7 -delete

echo "Backup criado: $BACKUP_FILE"
EOF

chmod +x ~/chatbots/backup.sh

# Adicionar ao cron (backup diário às 2h)
(crontab -l 2>/dev/null; echo "0 2 * * * /home/ubuntu/chatbots/backup.sh") | crontab -

# ============================================
# 17. MENSAGEM FINAL
# ============================================
echo ""
echo "=================================================="
print_status "CONFIGURAÇÃO COMPLETA!"
echo "=================================================="
echo ""
echo "📋 PRÓXIMOS PASSOS:"
echo ""
echo "1. Configure suas API keys:"
echo "   nano ~/.env"
echo ""
echo "2. Inicie os serviços:"
echo "   pm2 start ~/chatbots/ecosystem.config.js"
echo "   pm2 save"
echo "   pm2 startup"
echo ""
echo "3. Acesse seus chatbots:"
echo "   http://SEU-IP-PUBLICO/basic/"
echo "   http://SEU-IP-PUBLICO/rag/"
echo "   http://SEU-IP-PUBLICO/memory/"
echo ""
echo "4. Comandos úteis:"
echo "   pm2 list         # Ver serviços"
echo "   pm2 logs         # Ver logs"
echo "   pm2 monit        # Monitor"
echo "   pm2 restart all  # Reiniciar tudo"
echo ""
print_warning "NÃO ESQUEÇA de configurar suas API keys em ~/.env!"
echo ""
echo "=================================================="
print_status "Setup completo! 🎉"
echo "=================================================="
