/**
 * PM2 Ecosystem File
 * Configuração para rodar todos os chatbots com PM2
 */

module.exports = {
  apps: [
    // ============================================
    // LESSON 1: Chatbot Básico
    // ============================================
    {
      name: 'chatbot-basic',
      script: 'python3',
      args: 'claude_chat.py --web',
      cwd: '/home/ubuntu/chatbots/how-to-talk-to-an-llm',
      interpreter: '/home/ubuntu/chatbots/venv/bin/python3',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '500M',
      env: {
        PORT: 8001,
        NODE_ENV: 'production',
        PYTHONUNBUFFERED: '1'
      },
      error_file: '/home/ubuntu/chatbots/logs/chatbot-basic-error.log',
      out_file: '/home/ubuntu/chatbots/logs/chatbot-basic-out.log',
      time: true,
      // Restart strategies
      min_uptime: '10s',
      max_restarts: 10,
      restart_delay: 4000,
      // Graceful shutdown
      kill_timeout: 3000,
      wait_ready: true,
      listen_timeout: 3000
    },

    // ============================================
    // LESSON 2: Sistema RAG
    // ============================================
    {
      name: 'rag-system',
      script: 'python3',
      args: 'chatbot.py --web --port 8002',
      cwd: '/home/ubuntu/chatbots/learning-lesson-2-rag',
      interpreter: '/home/ubuntu/chatbots/venv/bin/python3',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '700M',
      env: {
        PORT: 8002,
        NODE_ENV: 'production',
        PYTHONUNBUFFERED: '1',
        LANCEDB_PATH: '/home/ubuntu/chatbots/databases/lancedb'
      },
      error_file: '/home/ubuntu/chatbots/logs/rag-system-error.log',
      out_file: '/home/ubuntu/chatbots/logs/rag-system-out.log',
      time: true,
      min_uptime: '10s',
      max_restarts: 10,
      restart_delay: 4000
    },

    // ============================================
    // LESSON 3: Chatbot com Memória
    // ============================================
    {
      name: 'memory-chatbot',
      script: 'python3',
      args: 'web_interface.py',
      cwd: '/home/ubuntu/chatbots/lesson-3-context-aware-chatbot',
      interpreter: '/home/ubuntu/chatbots/venv/bin/python3',
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: '800M',
      env: {
        PORT: 8003,
        NODE_ENV: 'production',
        PYTHONUNBUFFERED: '1',
        CONVERSATIONS_PATH: '/home/ubuntu/chatbots/databases/conversations'
      },
      error_file: '/home/ubuntu/chatbots/logs/memory-chatbot-error.log',
      out_file: '/home/ubuntu/chatbots/logs/memory-chatbot-out.log',
      time: true,
      min_uptime: '10s',
      max_restarts: 10,
      restart_delay: 4000
    },

    // ============================================
    // MONITOR DE SAÚDE (Health Check)
    // ============================================
    {
      name: 'health-monitor',
      script: 'health_check.js',
      cwd: '/home/ubuntu/chatbots/scripts',
      instances: 1,
      autorestart: true,
      watch: false,
      cron_restart: '*/5 * * * *', // Executa a cada 5 minutos
      env: {
        SERVICES: 'chatbot-basic,rag-system,memory-chatbot',
        ALERT_EMAIL: 'seu-email@exemplo.com'
      },
      error_file: '/home/ubuntu/chatbots/logs/health-monitor-error.log',
      out_file: '/home/ubuntu/chatbots/logs/health-monitor-out.log'
    }
  ],

  // ============================================
  // DEPLOY CONFIGURATION
  // ============================================
  deploy: {
    production: {
      user: 'ubuntu',
      host: 'SEU-IP-PUBLICO',
      ref: 'origin/main',
      repo: 'git@github.com:seu-usuario/seus-chatbots.git',
      path: '/home/ubuntu/chatbots',
      'post-deploy': 'source ~/.env && pm2 reload ecosystem.config.js --env production',
      'pre-deploy-local': 'echo "Deploying to production server"',
      env: {
        NODE_ENV: 'production'
      }
    }
  }
};
