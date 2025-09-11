# 🚀 QUICK START - AWS Chatbots em 15 Minutos!

## Se você tem pressa, siga estes passos rápidos:

### 1️⃣ Criar Conta AWS (5 min)
```bash
1. Vá em aws.amazon.com
2. Clique "Create Free Account"
3. Use email + cartão de crédito
4. Escolha "Basic (Free)" plan
```

### 2️⃣ Lançar Servidor EC2 (3 min)
```bash
1. Console AWS → EC2 → Launch Instance
2. Nome: "chatbot-server"
3. Ubuntu 22.04, t2.micro (free tier)
4. Criar key pair → Baixar .pem
5. Launch!
```

### 3️⃣ Conectar e Configurar (7 min)

**No seu computador:**
```bash
# Ajustar permissões da chave
chmod 400 chatbot-key.pem

# Conectar ao servidor
ssh -i chatbot-key.pem ubuntu@SEU-IP-PUBLICO

# Copiar e colar este comando COMPLETO:
curl -o setup.sh https://raw.githubusercontent.com/prcodex/lesson-4-aws-deployment/main/scripts/setup_aws_server.sh && chmod +x setup.sh && ./setup.sh
```

### 4️⃣ Configurar API Keys (1 min)
```bash
nano ~/.env

# Adicione suas chaves reais:
export ANTHROPIC_API_KEY="sk-ant-sua-chave-real"
export OPENAI_API_KEY="sk-sua-chave-real"

# Salve: Ctrl+O, Enter, Ctrl+X
source ~/.env
```

### 5️⃣ Iniciar Chatbots (1 min)
```bash
# Iniciar todos os serviços
pm2 start ~/chatbots/ecosystem.config.js
pm2 save
pm2 startup
```

## ✅ PRONTO! Acesse:

- **Chatbot Básico**: http://SEU-IP:8001
- **Sistema RAG**: http://SEU-IP:8002  
- **Memória Perfeita**: http://SEU-IP:8003

## 🆘 Problemas Comuns:

### "Connection refused"
```bash
# No Console AWS:
EC2 → Security Groups → Edit Inbound Rules
Add: Custom TCP, Port 8001-8003, Source: 0.0.0.0/0
```

### "Invalid API Key"
```bash
source ~/.env
echo $ANTHROPIC_API_KEY  # Deve mostrar sua chave
pm2 restart all
```

### "Out of memory"
```bash
# Upgrade para t2.small ou adicione swap:
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

## 💡 Comandos Úteis:
```bash
pm2 list          # Ver serviços rodando
pm2 logs          # Ver logs em tempo real
pm2 restart all   # Reiniciar tudo
pm2 monit         # Monitor visual
```

## 📱 Acesso Mobile:
Funciona em qualquer dispositivo! Use o IP público do EC2.

## 💰 Custos:
- **Free Tier**: Grátis por 12 meses (750h/mês)
- **Após Free Tier**: ~$8/mês (t2.micro)
- **API Claude**: ~$0.01 por conversa

---

**🎉 Parabéns! Seus chatbots estão na nuvem!**

Para o guia completo com todas as opções avançadas, veja o [README.md](README.md)
