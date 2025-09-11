# 🚀 Lesson 4: Complete AWS Deployment Guide for AI Chatbots

## 📚 Deploy ALL Your AI Projects on AWS - From Zero to Production!

### 🎯 O Que Vamos Fazer?

Este guia COMPLETO ensina como colocar TODOS os seus chatbots na nuvem AWS:
1. **how-to-talk-to-an-llm** - Chatbot básico com Claude
2. **learning-lesson-2-rag** - Sistema RAG com busca vetorial
3. **lesson-3-context-aware-chatbot** - Chatbot com memória perfeita
4. **Bonus**: Sistema completo com embeddings e databases

**Você vai aprender:**
- ☁️ Criar conta AWS e configurar tudo
- 🖥️ Subir servidores EC2
- 🔐 Gerenciar API keys com segurança
- 💾 Configurar databases na nuvem
- 🌐 Expor seus chatbots para o mundo
- 💰 Controlar custos
- 🚀 Deploy automático

## 📋 Índice Completo

1. [Preparação - Conta AWS](#1-preparação---criando-conta-aws)
2. [EC2 - Seu Servidor na Nuvem](#2-ec2---criando-seu-servidor)
3. [Instalação - Ambiente Python](#3-instalação---preparando-ambiente)
4. [Deploy Lesson 1 - Chatbot Básico](#4-deploy-lesson-1---chatbot-básico)
5. [Deploy Lesson 2 - Sistema RAG](#5-deploy-lesson-2---sistema-rag)
6. [Deploy Lesson 3 - Memória Perfeita](#6-deploy-lesson-3---memória-perfeita)
7. [Configuração Avançada](#7-configuração-avançada)
8. [Segurança e Custos](#8-segurança-e-custos)

---

## 1. Preparação - Criando Conta AWS

### 📝 Passo 1.1: Criar Conta AWS

1. **Acesse**: https://aws.amazon.com
2. **Clique em**: "Create an AWS Account"
3. **Preencha**:
   - Email
   - Senha forte
   - Nome da conta: "MeusProjetos-IA"

4. **Informações de Pagamento**:
   - AWS tem **Free Tier** (gratuito por 12 meses)
   - Precisa de cartão de crédito (não cobra se ficar no free tier)

5. **Verificação**:
   - SMS ou ligação telefônica
   - Digite o código

6. **Tipo de Conta**:
   - Escolha: "Personal"
   - Plano: "Basic (Free)"

### 🔑 Passo 1.2: Configurar IAM (Segurança)

```bash
# IMPORTANTE: Nunca use a conta root para operações diárias!

1. Entre no Console AWS
2. Busque por "IAM"
3. Clique em "Users" → "Add User"
4. Nome: "chatbot-developer"
5. Marque: "Programmatic access" e "AWS Console access"
6. Permissions: "AdministratorAccess" (para aprendizado)
7. SALVE as credenciais em local seguro!
```

### 🛡️ Passo 1.3: Configurar MFA (Segurança Extra)

```bash
1. IAM → Your Security Credentials
2. MFA → Activate MFA
3. Use Google Authenticator ou similar
4. Scan QR Code
5. Digite 2 códigos consecutivos
```

---

## 2. EC2 - Criando Seu Servidor

### 🖥️ Passo 2.1: Lançar Instância EC2

```bash
# No Console AWS:

1. Busque: "EC2"
2. Clique: "Launch Instance"
3. Configure:
```

**Nome e Tags:**
```
Name: chatbot-server
Project: ai-lessons
Environment: production
```

**Escolha do Sistema Operacional:**
```
Ubuntu Server 22.04 LTS (Free tier eligible)
Architecture: 64-bit (x86)
```

**Tipo de Instância:**
```
t2.micro (Free tier eligible)
- 1 vCPU
- 1 GB RAM
- Suficiente para começar!
```

**Key Pair (Login):**
```bash
1. Create new key pair
2. Name: "chatbot-key"
3. Type: RSA
4. Format: .pem (Linux/Mac) ou .ppk (Windows)
5. BAIXE E GUARDE O ARQUIVO! (você só baixa uma vez)
```

**Network Settings:**
```bash
1. Allow SSH from: My IP
2. Allow HTTP from: Anywhere
3. Allow HTTPS from: Anywhere
4. Adicione porta customizada: 8000-9000 (para seus apps)
```

**Storage:**
```
8 GB gp3 (Free tier)
Delete on termination: Yes
```

**Clique: Launch Instance**

### 🔌 Passo 2.2: Conectar ao Servidor

**Linux/Mac:**
```bash
# Ajuste permissões da chave
chmod 400 chatbot-key.pem

# Conecte ao servidor
ssh -i chatbot-key.pem ubuntu@SEU-IP-PUBLICO
```

**Windows (usando PuTTY):**
```bash
1. Baixe PuTTY: https://www.putty.org/
2. Converta .pem para .ppk usando PuTTYgen
3. Configure:
   - Host: SEU-IP-PUBLICO
   - Port: 22
   - SSH → Auth → Private key: selecione o .ppk
4. Clique: Open
```

### 📍 Passo 2.3: Elastic IP (IP Fixo)

```bash
# Para ter sempre o mesmo IP:

1. EC2 → Elastic IPs
2. Allocate Elastic IP
3. Associate com sua instância
4. Agora seu IP não muda quando reiniciar!
```

---

## 3. Instalação - Preparando Ambiente

### 🐍 Passo 3.1: Instalar Python e Dependências

```bash
# Conectado ao servidor AWS, execute:

# Atualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Python e pip
sudo apt install python3 python3-pip python3-venv -y

# Instalar git
sudo apt install git -y

# Instalar build tools (necessário para algumas bibliotecas)
sudo apt install build-essential python3-dev -y

# Verificar instalação
python3 --version  # Deve mostrar Python 3.10+
pip3 --version
```

### 📦 Passo 3.2: Criar Ambiente Virtual

```bash
# Criar pasta para projetos
mkdir ~/chatbots
cd ~/chatbots

# Criar ambiente virtual
python3 -m venv venv

# Ativar ambiente
source venv/bin/activate

# Atualizar pip
pip install --upgrade pip
```

### 🔐 Passo 3.3: Configurar Variáveis de Ambiente

```bash
# Criar arquivo de variáveis
nano ~/.env

# Adicione suas chaves (substitua pelos valores reais):
export ANTHROPIC_API_KEY="sk-ant-sua-chave-aqui"
export OPENAI_API_KEY="sk-sua-chave-openai"
export AWS_DEFAULT_REGION="us-east-1"

# Salve: Ctrl+O, Enter, Ctrl+X

# Carregar variáveis automaticamente
echo "source ~/.env" >> ~/.bashrc
source ~/.bashrc
```

---

## 4. Deploy Lesson 1 - Chatbot Básico

### 📥 Passo 4.1: Baixar e Instalar

```bash
cd ~/chatbots
source venv/bin/activate

# Clone o repositório
git clone https://github.com/prcodex/how-to-talk-to-an-llm.git
cd how-to-talk-to-an-llm

# Instalar dependências
pip install -r requirements.txt
```

### 🔧 Passo 4.2: Configurar para Produção

```bash
# Criar arquivo de configuração
nano config_production.py

# Adicione:
```
```python
import os

# Configurações de produção
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
HOST = "0.0.0.0"  # Escuta em todas as interfaces
PORT = 8001
DEBUG = False
```

### 🌐 Passo 4.3: Modificar para Web

```bash
# Editar o arquivo principal
nano claude_chat_aws.py

# Adicione no final:
```
```python
if __name__ == "__main__":
    # Para rodar no AWS
    demo = create_web_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=8001,
        share=False
    )
```

### 🚀 Passo 4.4: Executar com PM2

```bash
# Instalar PM2 (gerenciador de processos)
sudo npm install -g pm2

# Criar script de inicialização
nano start_chatbot.sh

# Adicione:
#!/bin/bash
source ~/chatbots/venv/bin/activate
source ~/.env
cd ~/chatbots/how-to-talk-to-an-llm
python3 claude_chat_aws.py

# Tornar executável
chmod +x start_chatbot.sh

# Iniciar com PM2
pm2 start start_chatbot.sh --name chatbot-basic
pm2 save
pm2 startup  # Configura auto-start
```

### 🔓 Passo 4.5: Abrir Portas no AWS

```bash
# No Console AWS:

1. EC2 → Security Groups
2. Selecione o grupo da sua instância
3. Edit inbound rules
4. Add rule:
   - Type: Custom TCP
   - Port: 8001
   - Source: 0.0.0.0/0 (Anywhere)
5. Save rules
```

**Acesse**: http://SEU-IP-PUBLICO:8001

---

## 5. Deploy Lesson 2 - Sistema RAG

### 📥 Passo 5.1: Instalar LanceDB e Dependências

```bash
cd ~/chatbots
source venv/bin/activate

# Clone o repositório
git clone https://github.com/prcodex/learning-lesson-2-rag.git
cd learning-lesson-2-rag

# Instalar dependências específicas
pip install lancedb openai numpy pandas matplotlib seaborn
```

### 💾 Passo 5.2: Configurar Database

```bash
# Criar pasta para database
mkdir -p ~/chatbots/databases/lancedb

# Configurar path
export LANCEDB_PATH="~/chatbots/databases/lancedb"
echo "export LANCEDB_PATH='~/chatbots/databases/lancedb'" >> ~/.bashrc
```

### 🔄 Passo 5.3: Processar PDFs (Se necessário)

```bash
# Criar pasta para PDFs
mkdir -p ~/chatbots/pdfs

# Upload PDFs via SCP (do seu computador):
scp -i chatbot-key.pem seus-pdfs/*.pdf ubuntu@SEU-IP:~/chatbots/pdfs/

# Processar PDFs
python3 process_pdfs.py --input ~/chatbots/pdfs --output $LANCEDB_PATH
```

### 🌐 Passo 5.4: Configurar Interface Web

```bash
# Modificar chatbot.py
nano chatbot_aws.py

# No final, adicione:
```
```python
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--web", action="store_true")
    parser.add_argument("--port", type=int, default=8002)
    args = parser.parse_args()
    
    if args.web:
        demo = create_gradio_interface()
        demo.launch(
            server_name="0.0.0.0",
            server_port=args.port,
            share=False
        )
```

### 🚀 Passo 5.5: Deploy com PM2

```bash
# Script de inicialização
nano start_rag.sh

#!/bin/bash
source ~/chatbots/venv/bin/activate
source ~/.env
cd ~/chatbots/learning-lesson-2-rag
python3 chatbot_aws.py --web --port 8002

chmod +x start_rag.sh
pm2 start start_rag.sh --name rag-system
```

**Acesse**: http://SEU-IP-PUBLICO:8002

---

## 6. Deploy Lesson 3 - Memória Perfeita

### 📥 Passo 6.1: Instalar e Configurar

```bash
cd ~/chatbots
source venv/bin/activate

# Clone
git clone https://github.com/prcodex/lesson-3-context-aware-chatbot.git
cd lesson-3-context-aware-chatbot

# Instalar dependências
pip install anthropic tiktoken python-dotenv
```

### 💾 Passo 6.2: Configurar Armazenamento Persistente

```bash
# Usar EBS para dados persistentes
mkdir -p /mnt/conversations
ln -s /mnt/conversations ~/chatbots/lesson-3-context-aware-chatbot/conversations

# Configurar permissões
chmod 755 /mnt/conversations
```

### 🌐 Passo 6.3: Interface Web Completa

```bash
# Criar interface web
nano web_interface.py
```
```python
import gradio as gr
from context_aware_chatbot import ContextAwareChatbot

def create_web_app():
    def chat_function(message, history, user_id):
        bot = ContextAwareChatbot(user_id or "default")
        response = bot.send_message(message)
        return response
    
    interface = gr.Interface(
        fn=chat_function,
        inputs=[
            gr.Textbox(label="Mensagem"),
            gr.State(),
            gr.Textbox(label="Seu ID (opcional)", value="")
        ],
        outputs="text",
        title="Chatbot com Memória Perfeita"
    )
    
    return interface

if __name__ == "__main__":
    app = create_web_app()
    app.launch(server_name="0.0.0.0", server_port=8003)
```

### 🚀 Passo 6.4: Deploy

```bash
# Script
nano start_memory.sh

#!/bin/bash
source ~/chatbots/venv/bin/activate
source ~/.env
cd ~/chatbots/lesson-3-context-aware-chatbot
python3 web_interface.py

chmod +x start_memory.sh
pm2 start start_memory.sh --name memory-chatbot
```

**Acesse**: http://SEU-IP-PUBLICO:8003

---

## 7. Configuração Avançada

### 🔄 Passo 7.1: Nginx como Proxy Reverso

```bash
# Instalar Nginx
sudo apt install nginx -y

# Configurar
sudo nano /etc/nginx/sites-available/chatbots

# Adicione:
```
```nginx
server {
    listen 80;
    server_name SEU-IP-PUBLICO;

    location /basic/ {
        proxy_pass http://localhost:8001/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /rag/ {
        proxy_pass http://localhost:8002/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /memory/ {
        proxy_pass http://localhost:8003/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
# Ativar configuração
sudo ln -s /etc/nginx/sites-available/chatbots /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 🎯 Passo 7.2: Embeddings com AWS

```bash
# Instalar AWS SDK
pip install boto3

# Criar arquivo para embeddings
nano aws_embeddings.py
```
```python
import boto3
from openai import OpenAI

class AWSEmbeddings:
    def __init__(self):
        # Usar S3 para armazenar embeddings
        self.s3 = boto3.client('s3')
        self.bucket = 'meus-embeddings'
        
        # OpenAI para gerar embeddings
        self.openai = OpenAI()
    
    def generate_embedding(self, text):
        response = self.openai.embeddings.create(
            input=text,
            model="text-embedding-3-small"
        )
        return response.data[0].embedding
    
    def save_to_s3(self, embedding, key):
        # Salvar no S3
        self.s3.put_object(
            Bucket=self.bucket,
            Key=f"embeddings/{key}.json",
            Body=json.dumps(embedding)
        )
    
    def load_from_s3(self, key):
        # Carregar do S3
        response = self.s3.get_object(
            Bucket=self.bucket,
            Key=f"embeddings/{key}.json"
        )
        return json.loads(response['Body'].read())
```

### 🗄️ Passo 7.3: RDS para Database

```bash
# No Console AWS:

1. RDS → Create database
2. Engine: PostgreSQL (free tier)
3. Templates: Free tier
4. Settings:
   - DB instance identifier: chatbot-db
   - Master username: admin
   - Password: SuaSenhaForte123!
5. Instance: db.t3.micro
6. Storage: 20 GB
7. Connectivity: Same VPC as EC2
8. Create database

# Conectar do Python:
```
```python
import psycopg2

conn = psycopg2.connect(
    host="seu-endpoint-rds.amazonaws.com",
    database="chatbots",
    user="admin",
    password="SuaSenhaForte123!"
)
```

### 📊 Passo 7.4: CloudWatch para Monitoramento

```bash
# Instalar agente CloudWatch
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i amazon-cloudwatch-agent.deb

# Configurar logs
sudo nano /opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json

# Adicione:
```
```json
{
  "logs": {
    "logs_collected": {
      "files": {
        "collect_list": [
          {
            "file_path": "/home/ubuntu/.pm2/logs/*.log",
            "log_group_name": "chatbots",
            "log_stream_name": "{instance_id}"
          }
        ]
      }
    }
  }
}
```

---

## 8. Segurança e Custos

### 🔐 Passo 8.1: Melhores Práticas de Segurança

```bash
# 1. HTTPS com Let's Encrypt
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d seu-dominio.com

# 2. Firewall
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable

# 3. Secrets Manager para API Keys
# No Console AWS:
# Secrets Manager → Store new secret
# Adicione suas API keys
```

```python
# Usar Secrets Manager no código:
import boto3
import json

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])

# Usar:
secrets = get_secret("chatbot-api-keys")
ANTHROPIC_API_KEY = secrets['anthropic_key']
```

### 💰 Passo 8.2: Otimização de Custos

```bash
# 1. Auto Scaling
# Configure para desligar à noite:

# Criar script
nano auto_shutdown.sh

#!/bin/bash
# Desliga às 23h
pm2 stop all

# Cron job
crontab -e
0 23 * * * /home/ubuntu/auto_shutdown.sh
0 7 * * * pm2 restart all

# 2. Usar Spot Instances (70% mais barato)
# Ao criar EC2, escolha "Spot" em vez de "On-Demand"

# 3. Reserved Instances (para produção)
# Comprometa-se com 1 ano = 40% desconto
```

### 📊 Passo 8.3: Monitorar Custos

```bash
# No Console AWS:

1. Billing → Cost Explorer
2. Create budget:
   - Monthly budget: $10
   - Alert at: 80%
   - Email notification

3. Cost Allocation Tags:
   - Project: chatbots
   - Environment: production
   - Owner: seu-nome
```

---

## 🎯 Comandos Úteis

### PM2 - Gerenciar Processos
```bash
pm2 list              # Ver todos os processos
pm2 logs              # Ver logs
pm2 restart all       # Reiniciar tudo
pm2 stop chatbot-basic # Parar específico
pm2 delete all        # Remover todos
pm2 monit             # Monitor em tempo real
```

### AWS CLI - Comandos Úteis
```bash
# Instalar AWS CLI
sudo apt install awscli -y
aws configure

# Comandos úteis
aws ec2 describe-instances  # Ver instâncias
aws s3 ls                   # Listar buckets
aws rds describe-db-instances # Ver databases
aws cost-explorer get-cost-and-usage # Ver custos
```

### Backup e Restore
```bash
# Backup das conversas
tar -czf backup-$(date +%Y%m%d).tar.gz ~/chatbots/*/conversations/

# Upload para S3
aws s3 cp backup-*.tar.gz s3://meu-bucket-backup/

# Restore
aws s3 cp s3://meu-bucket-backup/backup-20240101.tar.gz .
tar -xzf backup-20240101.tar.gz
```

---

## 🚨 Troubleshooting

### Problema: "Connection refused"
```bash
# Verificar se o serviço está rodando
pm2 list

# Verificar logs
pm2 logs nome-do-app

# Verificar firewall
sudo ufw status

# Verificar Security Group no AWS
```

### Problema: "Out of memory"
```bash
# Ver memória
free -h

# Limpar cache
sudo sh -c 'echo 3 > /proc/sys/vm/drop_caches'

# Aumentar swap
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Problema: "API key invalid"
```bash
# Verificar variáveis
echo $ANTHROPIC_API_KEY

# Recarregar
source ~/.env

# Verificar no PM2
pm2 restart all --update-env
```

---

## 📈 Próximos Passos

### 1. Domínio Próprio
```bash
# Route 53 → Hosted zones
# Registrar domínio
# Apontar para Elastic IP
```

### 2. CI/CD com GitHub Actions
```yaml
# .github/workflows/deploy.yml
name: Deploy to AWS
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to EC2
        run: |
          ssh -i ${{ secrets.SSH_KEY }} ubuntu@${{ secrets.HOST }} "
            cd ~/chatbots/projeto
            git pull
            pm2 restart all
          "
```

### 3. Kubernetes (Avançado)
```bash
# EKS - Elastic Kubernetes Service
# Para escalar para milhares de usuários
```

---

## 🎉 Parabéns!

Você agora tem:
- ✅ 3 chatbots rodando na AWS
- ✅ Acesso mundial via internet
- ✅ Monitoramento e logs
- ✅ Backup automático
- ✅ Segurança configurada
- ✅ Controle de custos

**Seus URLs:**
- Chatbot Básico: http://SEU-IP:8001
- Sistema RAG: http://SEU-IP:8002
- Memória Perfeita: http://SEU-IP:8003

---

## 📚 Recursos Adicionais

- [AWS Free Tier](https://aws.amazon.com/free/)
- [EC2 Documentation](https://docs.aws.amazon.com/ec2/)
- [PM2 Documentation](https://pm2.keymetrics.io/)
- [Nginx Guide](https://nginx.org/en/docs/)
- [CloudWatch](https://aws.amazon.com/cloudwatch/)

---

## 🆘 Suporte

- Abra uma issue no GitHub
- AWS Support (se tiver plano)
- Stack Overflow com tag `aws-ec2`

---

⭐ **Se este guia te ajudou, dê uma estrela no GitHub!**

🚀 **Agora seus chatbots estão na nuvem, acessíveis de qualquer lugar do mundo!**
