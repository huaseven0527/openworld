<template>
  <div class="home">
    <div class="hero">
      <h1>🌍 OpenWorld 开源世界</h1>
      <p class="subtitle">统一AI模型调用平台 - 一个接口，调用所有主流AI模型</p>
      <div class="cta">
        <button class="btn btn-primary" @click="$router.push('/chat')">开始使用</button>
        <button class="btn btn-secondary" @click="$router.push('/compare')">模型对比</button>
      </div>
    </div>
    
    <div class="features">
      <h2>支持的模型</h2>
      <div class="model-grid">
        <div v-for="model in models" :key="model.id" class="model-card">
          <div class="model-header">
            <span class="provider-badge" :class="model.provider.toLowerCase()">
              {{ model.provider }}
            </span>
          </div>
          <h3>{{ model.name }}</h3>
          <p class="context">上下文: {{ formatNumber(model.context_window) }} tokens</p>
          <p class="pricing">
            输入: ${{ model.pricing?.input || 0 }}/M | 
            输出: ${{ model.pricing?.output || 0 }}/M
          </p>
          <div class="capabilities">
            <span v-for="cap in model.capabilities" :key="cap" class="cap-tag">
              {{ cap }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Home',
  data() {
    return {
      models: []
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
    formatNumber(num) {
      if (num >= 1000000) return (num / 1000000).toFixed(0) + 'M'
      if (num >= 1000) return (num / 1000).toFixed(0) + 'K'
      return num
    }
  }
}
</script>

<style scoped>
.home {
  padding: 2rem 0;
}

.hero {
  text-align: center;
  padding: 4rem 2rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  color: white;
  margin-bottom: 3rem;
}

.hero h1 {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.subtitle {
  font-size: 1.25rem;
  opacity: 0.9;
  margin-bottom: 2rem;
}

.cta {
  display: flex;
  gap: 1rem;
  justify-content: center;
}

.btn {
  padding: 0.75rem 2rem;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.2);
}

.btn-primary {
  background: white;
  color: #667eea;
}

.btn-secondary {
  background: rgba(255,255,255,0.2);
  color: white;
}

.features {
  padding: 2rem 0;
}

.features h2 {
  text-align: center;
  margin-bottom: 2rem;
  font-size: 2rem;
}

.model-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.5rem;
}

.model-card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: transform 0.2s, box-shadow 0.2s;
}

.model-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.15);
}

.model-header {
  margin-bottom: 0.75rem;
}

.provider-badge {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
}

.provider-badge.openai { background: #e8f5e9; color: #2e7d32; }
.provider-badge.anthropic { background: #fff3e0; color: #e65100; }
.provider-badge.google { background: #e3f2fd; color: #1565c0; }
.provider-badge.deepseek { background: #f3e5f5; color: #7b1fa2; }
.provider-badge.alibaba { background: #fce4ec; color: #c2185b; }

.model-card h3 {
  font-size: 1.25rem;
  margin-bottom: 0.5rem;
}

.context, .pricing {
  font-size: 0.875rem;
  color: #666;
  margin-bottom: 0.5rem;
}

.capabilities {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 1rem;
}

.cap-tag {
  padding: 0.25rem 0.5rem;
  background: #f0f0f0;
  border-radius: 4px;
  font-size: 0.75rem;
}
</style>
