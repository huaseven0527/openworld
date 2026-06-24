<template>
  <div class="compare-container">
    <div class="header">
      <h2>模型对比</h2>
      <p>同一问题，多个模型回答对比</p>
    </div>
    
    <div class="controls">
      <div class="model-selector">
        <label>选择对比模型：</label>
        <div class="checkbox-group">
          <label v-for="model in models" :key="model.id" class="checkbox-label">
            <input type="checkbox" v-model="selectedModels" :value="model.id">
            <span>{{ model.name }}</span>
          </label>
        </div>
      </div>
      
      <div class="settings">
        <label>
          Temperature: {{ temperature }}
          <input type="range" v-model.number="temperature" min="0" max="2" step="0.1">
        </label>
      </div>
    </div>
    
    <div class="input-area">
      <textarea 
        v-model="userInput" 
        placeholder="输入要对比的问题..."
        rows="3"
      ></textarea>
      <button class="btn btn-compare" @click="compareModels" :disabled="isLoading || selectedModels.length < 2">
        {{ isLoading ? '对比中...' : '开始对比' }}
      </button>
    </div>
    
    <div v-if="results.length > 0" class="results">
      <h3>对比结果</h3>
      <div class="results-grid">
        <div v-for="result in results" :key="result.model" class="result-card">
          <div class="result-header">
            <span class="model-name">{{ getModelName(result.model) }}</span>
            <span class="provider">{{ getModelProvider(result.model) }}</span>
          </div>
          <div class="result-content">
            <div v-if="result.error" class="error">{{ result.error }}</div>
            <div v-else class="response" v-html="formatMessage(result.content)"></div>
          </div>
          <div v-if="!result.error && result.usage" class="result-footer">
            <span>输入: {{ result.usage.prompt_tokens }} tokens</span>
            <span>输出: {{ result.usage.completion_tokens }} tokens</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Compare',
  data() {
    return {
      models: [],
      selectedModels: ['gpt-5.4', 'claude-sonnet-4-6', 'deepseek-v4-flash'],
      userInput: '',
      temperature: 0.7,
      results: [],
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
    async compareModels() {
      if (!this.userInput.trim() || this.selectedModels.length < 2) return
      
      this.isLoading = true
      this.results = []
      
      try {
        const response = await fetch('/api/compare', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            models: this.selectedModels,
            messages: [{ role: 'user', content: this.userInput }],
            temperature: this.temperature,
            max_tokens: 2048
          })
        })
        
        const data = await response.json()
        this.results = data.responses
      } catch (error) {
        console.error('Failed to compare models:', error)
      } finally {
        this.isLoading = false
      }
    },
    getModelName(modelId) {
      const model = this.models.find(m => m.id === modelId)
      return model ? model.name : modelId
    },
    getModelProvider(modelId) {
      const model = this.models.find(m => m.id === modelId)
      return model ? model.provider : ''
    },
    formatMessage(content) {
      return content
        .replace(/\n/g, '<br>')
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    }
  }
}
</script>

<style scoped>
.compare-container {
  max-width: 100%;
}

.header {
  text-align: center;
  margin-bottom: 2rem;
}

.header h2 {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.header p {
  color: #666;
}

.controls {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  margin-bottom: 1.5rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.model-selector {
  margin-bottom: 1rem;
}

.model-selector label {
  display: block;
  margin-bottom: 0.75rem;
  font-weight: 500;
}

.checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
}

.checkbox-label input {
  width: 18px;
  height: 18px;
}

.settings {
  padding-top: 1rem;
  border-top: 1px solid #eee;
}

.settings label {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.settings input[type="range"] {
  flex: 1;
  max-width: 200px;
}

.input-area {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  margin-bottom: 1.5rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.input-area textarea {
  width: 100%;
  padding: 1rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
  font-family: inherit;
  resize: vertical;
  margin-bottom: 1rem;
}

.input-area textarea:focus {
  outline: none;
  border-color: #2563eb;
}

.btn-compare {
  width: 100%;
  padding: 0.75rem;
  background: #2563eb;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
}

.btn-compare:hover:not(:disabled) {
  background: #1d4ed8;
}

.btn-compare:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.results {
  margin-top: 2rem;
}

.results h3 {
  margin-bottom: 1rem;
  font-size: 1.25rem;
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1.5rem;
}

.result-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem 1.5rem;
  background: #f8f9fa;
  border-bottom: 1px solid #eee;
}

.model-name {
  font-weight: 600;
}

.provider {
  font-size: 0.875rem;
  color: #666;
}

.result-content {
  padding: 1.5rem;
  min-height: 150px;
  max-height: 400px;
  overflow-y: auto;
}

.result-content .error {
  color: #dc2626;
  background: #fef2f2;
  padding: 1rem;
  border-radius: 8px;
}

.result-content .response {
  line-height: 1.6;
}

.result-content .response code {
  background: #f0f0f0;
  padding: 0.125rem 0.375rem;
  border-radius: 4px;
  font-family: monospace;
}

.result-footer {
  display: flex;
  justify-content: space-between;
  padding: 0.75rem 1.5rem;
  background: #f8f9fa;
  border-top: 1px solid #eee;
  font-size: 0.75rem;
  color: #666;
}
</style>
