<template>
  <div class="chat-container">
    <div class="sidebar">
      <h3>选择模型</h3>
      <select v-model="selectedModel" class="model-select">
        <option v-for="model in models" :key="model.id" :value="model.id">
          {{ model.name }} ({{ model.provider }})
        </option>
      </select>
      
      <div class="settings">
        <label>
          <span>Temperature: {{ temperature }}</span>
          <input type="range" v-model.number="temperature" min="0" max="2" step="0.1">
        </label>
        <label>
          <span>Max Tokens: {{ maxTokens }}</span>
          <input type="range" v-model.number="maxTokens" min="100" max="4096" step="100">
        </label>
      </div>
      
      <button class="btn btn-clear" @click="clearChat">清空对话</button>
    </div>
    
    <div class="main">
      <div class="messages" ref="messagesContainer">
        <div v-if="messages.length === 0" class="empty-state">
          <p>👋 开始与AI对话吧！</p>
        </div>
        <div v-for="(msg, index) in messages" :key="index" 
             :class="['message', msg.role]">
          <div class="message-avatar">
            {{ msg.role === 'user' ? '👤' : '🤖' }}
          </div>
          <div class="message-content">
            <div class="message-text" v-html="formatMessage(msg.content)"></div>
          </div>
        </div>
        <div v-if="isLoading" class="message assistant">
          <div class="message-avatar">🤖</div>
          <div class="message-content">
            <div class="typing-indicator">
              <span></span><span></span><span></span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="input-area">
        <textarea 
          v-model="userInput" 
          @keydown.enter.exact="sendMessage"
          placeholder="输入消息... (Enter 发送)"
          :disabled="isLoading"
        ></textarea>
        <button class="btn btn-send" @click="sendMessage" :disabled="isLoading || !userInput.trim()">
          {{ isLoading ? '发送中...' : '发送' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Chat',
  data() {
    return {
      models: [],
      selectedModel: 'deepseek-v4-flash',
      messages: [],
      userInput: '',
      temperature: 0.7,
      maxTokens: 2048,
      isLoading: false
    }
  },
  async mounted() {
    await this.fetchModels()
  },
  methods: {
    async fetchModels() {
      try {
        const response = await fetch('/api/models')
        this.models = await response.json()
      } catch (error) {
        console.error('Failed to fetch models:', error)
      }
    },
    async sendMessage() {
      if (!this.userInput.trim() || this.isLoading) return
      
      const userMessage = this.userInput.trim()
      this.messages.push({ role: 'user', content: userMessage })
      this.userInput = ''
      this.isLoading = true
      
      this.$nextTick(() => {
        this.scrollToBottom()
      })
      
      try {
        const response = await fetch('/api/stream', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            model: this.selectedModel,
            messages: this.messages,
            temperature: this.temperature,
            max_tokens: this.maxTokens,
            stream: true
          })
        })
        
        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        let assistantMessage = ''
        
        this.messages.push({ role: 'assistant', content: '' })
        const lastIndex = this.messages.length - 1
        
        while (true) {
          const { done, value } = await reader.read()
          if (done) break
          
          const chunk = decoder.decode(value)
          const lines = chunk.split('\n')
          
          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6)
              if (data === '[DONE]') break
              
              try {
                const parsed = JSON.parse(data)
                if (parsed.content) {
                  assistantMessage += parsed.content
                  this.messages[lastIndex].content = assistantMessage
                  this.$nextTick(() => {
                    this.scrollToBottom()
                  })
                }
              } catch (e) {
                // Ignore parse errors
              }
            }
          }
        }
      } catch (error) {
        console.error('Failed to send message:', error)
        this.messages.push({
          role: 'assistant',
          content: '抱歉，发送消息时出现错误。请检查API配置。'
        })
      } finally {
        this.isLoading = false
        this.$nextTick(() => {
          this.scrollToBottom()
        })
      }
    },
    clearChat() {
      this.messages = []
    },
    scrollToBottom() {
      const container = this.$refs.messagesContainer
      if (container) {
        container.scrollTop = container.scrollHeight
      }
    },
    formatMessage(content) {
      // 简单的Markdown格式化
      return content
        .replace(/\n/g, '<br>')
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    }
  }
}
</script>

<style scoped>
.chat-container {
  display: flex;
  height: calc(100vh - 140px);
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.sidebar {
  width: 260px;
  padding: 1.5rem;
  border-right: 1px solid #eee;
  display: flex;
  flex-direction: column;
}

.sidebar h3 {
  margin-bottom: 1rem;
  font-size: 1rem;
}

.model-select {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 0.875rem;
  margin-bottom: 1.5rem;
}

.settings {
  flex: 1;
}

.settings label {
  display: block;
  margin-bottom: 1rem;
}

.settings label span {
  display: block;
  margin-bottom: 0.5rem;
  font-size: 0.875rem;
  color: #666;
}

.settings input[type="range"] {
  width: 100%;
}

.btn-clear {
  width: 100%;
  padding: 0.75rem;
  background: #f5f5f5;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.875rem;
}

.btn-clear:hover {
  background: #e0e0e0;
}

.main {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 1.5rem;
}

.empty-state {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
  font-size: 1.25rem;
}

.message {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.5rem;
  max-width: 80%;
}

.message.user {
  margin-left: auto;
  flex-direction: row-reverse;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
  flex-shrink: 0;
}

.message-content {
  background: #f5f5f5;
  padding: 1rem;
  border-radius: 12px;
}

.message.user .message-content {
  background: #2563eb;
  color: white;
}

.message-text {
  line-height: 1.6;
}

.message-text code {
  background: rgba(0,0,0,0.1);
  padding: 0.125rem 0.375rem;
  border-radius: 4px;
  font-family: monospace;
}

.typing-indicator {
  display: flex;
  gap: 4px;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #999;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out;
}

.typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
.typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}

.input-area {
  padding: 1rem 1.5rem;
  border-top: 1px solid #eee;
  display: flex;
  gap: 1rem;
}

.input-area textarea {
  flex: 1;
  padding: 0.75rem 1rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  resize: none;
  font-size: 1rem;
  font-family: inherit;
  min-height: 48px;
  max-height: 120px;
}

.input-area textarea:focus {
  outline: none;
  border-color: #2563eb;
}

.btn-send {
  padding: 0.75rem 1.5rem;
  background: #2563eb;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
  transition: background 0.2s;
}

.btn-send:hover:not(:disabled) {
  background: #1d4ed8;
}

.btn-send:disabled {
  background: #ccc;
  cursor: not-allowed;
}
</style>
