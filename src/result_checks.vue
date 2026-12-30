<!-- 結果與解讀頁。所有數值由 ui.py 讀取，按鈕只切換呈現方式。 -->
<template>
  <section class="section qc" aria-label="穩健性與補充檢驗">
    <div class="qc-top">
      <h2>穩健性與補充檢驗</h2>
      <span>{{ checks.period }}</span>
    </div>
    <div class="qc-choices" role="group" aria-label="切換檢驗">
      <button v-for="(item, i) in tests" :key="item.name" type="button" :aria-pressed="mode === i"
              @click="mode = i">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor"
             stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path :d="item.icon"/>
        </svg>
        <span><strong>{{ item.name }}</strong><small>{{ item.summary }}</small></span>
      </button>
    </div>

    <div class="qc-compact" aria-live="polite">{{ tests[mode].summary }}</div>
    <div class="qc-toolbar">
      <div>
        <h3>{{ tests[mode].question }}</h3>
        <div v-if="mode === 0">
          {{ checks.after }} 平均差距。<span class="qc-guide">紅色虛線標出顯著水準，</span>p 值低於 0.05 才達顯著。
        </div>
        <div v-else-if="mode === 1">
          {{ scope }}。逐一移除權重超過 1% 的網格，重新估計 {{ checks.after }} 的平均差距。
        </div>
        <div v-else>
          {{ scope }}。用 {{ period.fit }} 配對（{{ period.nFit }} 季），檢查 {{ period.test }}（{{ period.nTest }} 季）。
        </div>
      </div>
      <div v-if="mode === 0" class="qc-filter">
        <span>捐贈池</span>
        <div role="group" aria-label="捐贈池">
          <button type="button" v-for="(name, i) in checks.pools" :key="name"
                  :aria-pressed="poolIndex === i" @click="poolIndex = i">{{ name }}</button>
        </div>
      </div>
      <div v-else-if="mode === 1" class="qc-key">
        <span><i></i>主分析</span><span><i></i>逐格移除範圍</span>
      </div>
      <div v-else class="qc-filter">
        <span>假裝通車季度</span>
        <div role="group" aria-label="假裝通車季度">
          <button type="button" v-for="q in checks.quarters" :key="q.name"
                  :aria-pressed="quarter === q.name" @click="quarter = q.name">{{ q.name }}</button>
        </div>
      </div>
    </div>

    <div class="qc-touch">點選車站列，查看該站的解讀。</div>
    <!-- 車站、量尺與實際數值分欄，不讓標籤蓋住資料點。 -->
    <div class="qc-chart" :class="'qc-mode-' + mode" role="group" aria-label="選取車站查看解讀">
      <div class="qc-cols qc-head" aria-hidden="true">
        <span>車站</span>
        <span v-if="mode === 0">步行距離</span>
        <span v-if="mode === 2" class="qc-when">差距的<wbr>計算期間</span>
        <span class="qc-measure">
          <span class="qc-scale">
            <span v-for="v in ticks" :key="v" :style="{left: pos(v)}">{{ v > 0 ? '+' : '' }}{{ v }}</span>
          </span>
          <span>{{ mode === 1 ? '主分析' : '單價差距' }}</span>
        </span>
        <span v-if="mode === 0" class="qc-measure qc-p">
          <span class="qc-scale">
            <span v-for="v in [0, 0.25, 0.5, 0.75, 1]" :key="v" :style="{left: pct(v)}">{{ v }}</span>
          </span>
          <span>p 值</span>
        </span>
        <span v-if="mode === 1" class="qc-span">逐格移除後的差距</span>
      </div>

      <button type="button" v-for="(site, index) in checks.sites" :key="site.id"
              class="qc-row qc-cols" :aria-pressed="focus === index" @click="focus = index">
        <span class="qc-station"><b>{{ site.id }}</b>{{ site.name }}</span>
        <template v-if="mode !== 1">
          <span v-for="(line, j) in series(site)" :key="j" class="qc-line" :class="{secondary: j === 1}">
            <span class="qc-series">{{ line.label }}<small v-if="line.when">{{ line.when }}</small></span>
            <template v-if="line.value">
              <span class="qc-measure">
                <span class="qc-track" aria-hidden="true">
                  <i class="qc-zero" :style="{left: pos(0)}"></i>
                  <i class="qc-bar" :style="segment(0, line.value.gap)"></i>
                </span>
                <strong><span class="qc-sr">單價差距</span>{{ gap(line.value.gap) }}</strong>
              </span>
              <span v-if="mode === 0" class="qc-measure qc-p">
                <span class="qc-track" aria-hidden="true">
                  <i class="qc-threshold"></i>
                  <i class="qc-dot" :style="{left: pct(line.value.p)}"></i>
                </span>
                <strong><span class="qc-sr">p 值</span>{{ line.value.p.toFixed(2) }}</strong>
              </span>
            </template>
            <span v-else class="qc-missing">交易不足，未估計</span>
          </span>
        </template>
        <template v-else>
          <span class="qc-measure">
            <span class="qc-track" aria-hidden="true">
              <i class="qc-zero" :style="{left: pos(0)}"></i>
              <i class="qc-bar qc-range" :style="segment(site.drop.low, site.drop.high)"></i>
              <i class="qc-dot" :style="{left: pos(site.main.gap)}"></i>
            </span>
            <strong><span class="qc-sr">主分析</span>{{ gap(site.main.gap) }}</strong>
          </span>
          <span class="qc-span"><span class="qc-sr">逐格移除範圍</span>{{ gap(site.drop.low) }} ～ {{ gap(site.drop.high) }}</span>
        </template>
      </button>
    </div>

    <div class="qc-reading" aria-live="polite" aria-atomic="true">
      <strong>{{ current.id }} {{ current.name }}</strong>
      <span v-if="mode === 0">
        使用「{{ checks.pools[poolIndex] }}」捐贈池，步行範圍從 {{ checks.walks[0] }}縮至 {{ checks.walks[1] }}，<template v-if="compare[1]">單價差距從 <b>{{ gap(compare[0].gap) }}</b> 變為 <b>{{ gap(compare[1].gap) }}</b>，
          p 值從 {{ compare[0].p.toFixed(2) }} 變為 {{ compare[1].p.toFixed(2) }}。</template>
        <template v-else>最少的一季只有 {{ current.least }} 筆，未達每季 {{ checks.minimum }} 筆的門檻，無法比較。</template>
      </span>
      <span v-else-if="mode === 1">
        單獨移除權重最大的網格 {{ current.drop.grid }}（{{ current.drop.weight.toFixed(1) }}%）後，
        差距從 <b>{{ gap(current.main.gap) }}</b> 變為 <b>{{ gap(current.drop.gap) }}</b>，
        p 值從 {{ current.main.p.toFixed(2) }} 變為 {{ current.drop.p.toFixed(2) }}。
      </span>
      <span v-else>
        假裝 {{ quarter }} 通車，差距為 <b>{{ gap(fake) }}</b>，真正通車後為 <b>{{ gap(current.main.gap) }}</b>。
        {{ Math.abs(fake) > Math.abs(current.main.gap) ? '尚未通車就出現更大的絕對差距，解讀通車後的結果要格外保守。' : '這次的絕對差距較小，仍無法確定合成單價能準確預測通車後的走勢。' }}
      </span>
    </div>

    <div class="qc-notes" v-if="mode === 1" key="drop">
      <p>橫線越短，代表逐格移除後的結果越接近。這是敏感度範圍，無法用來判斷統計顯著性。
        圓點為保留全部 {{ checks.donors }} 個候選網格時的估計。</p>
    </div>
    <div class="qc-notes" v-else-if="mode === 2" key="placebo">
      <table>
        <caption>三個假裝通車季度的比較：假裝通車後至 {{ checks.preEnd }} 的平均單價差距（%）· {{ scope }}</caption>
        <thead><tr><th>車站</th><th v-for="q in checks.quarters" :key="q.name">{{ q.name }}</th></tr></thead>
        <tbody><tr v-for="site in checks.sites" :key="site.id">
          <th>{{ site.id }}</th>
          <td v-for="q in checks.quarters" :key="q.name" :class="{ 'qc-picked': q.name === quarter }">{{ gap(site.fake[q.name]) }}</td>
        </tr></tbody>
      </table>
      <p>A18 的差距有正有負。A17 三次的配對誤差均為 0，能貼合的權重可能不只一組，結果可能隨求解器改變。
        通車前的價差也可能反映市場預期，現有資料無法區分預期效果與模型誤差。</p>
      <p>假裝通車只用 5–7 季配對，真正通車後（{{ checks.after }}）用 {{ checks.nBefore }} 季配對，兩條長條不能當成完全相同的比較。
        三次檢查的期間重疊，結果僅供參考。事前選定 <b>2016Q1</b> 為主要檢查季度。</p>
    </div>
  </section>
</template>

<script>
module.exports = {
  data() {
    return { mode: 0, poolIndex: 0, quarter: '2016Q1', focus: 0 }
  },
  computed: {
    tests() {
      return [
        { name: '設定比較', summary: this.checks.settingSummary, question: '換個步行距離或捐贈池，結論會變嗎？',
          icon: 'M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0' },
        { name: '逐格移除', summary: this.checks.dropSummary, question: '單價差距會不會只靠某一個網格？',
          icon: 'M3 3h7v7H3zM3 14h7v7H3zM14 14h7v7h-7zM15 6.5h6' },
        { name: '假裝提早通車', summary: 'A17、A18 在通車前已有較大差距', question: '還沒通車時，模型也會出現差距嗎？',
          icon: 'M3 5v5h5M3.5 10a9 9 0 1 1 1 7M12 7v5l3 2' }
      ]
    },
    scope() { return '步行 ' + this.checks.walks[0] + '、' + this.checks.pools[0] + '捐贈池' },
    current() { return this.checks.sites[this.focus] },
    compare() { return this.current.pairs[this.poolIndex] },
    period() { return this.checks.quarters.find(q => q.name === this.quarter) },
    fake() { return this.current.fake[this.quarter] },
    // 同一檢驗的刻度固定，切換捐贈池或季度時方便比較。
    ticks() { return this.mode === 2 ? [-30, -20, -10, 0, 10, 20] : [-12, -9, -6, -3, 0, 3] }
  },
  methods: {
    series(site) {
      if (this.mode === 0) {
        return this.checks.walks.map((label, i) => ({label, value: site.pairs[this.poolIndex][i]}))
      }
      return [{label: '假裝通車後', when: this.period.test, value: {gap: site.fake[this.quarter]}}, {label: '真正通車後', when: this.checks.after, value: site.main}]
    },
    // 來源保留三位小數。先轉成千分位整數再四捨五入，以免浮點誤差影響進位。
    gap(n) {
      const tenths = Math.round(Math.round(Math.abs(n) * 1000) / 100)
      return (n < 0 ? '−' : n > 0 ? '+' : '') + (tenths / 10).toFixed(1) + '%'
    },
    pct(n) { return (n * 100) + '%' },
    pos(n) { return this.pct((n - this.ticks[0]) / (this.ticks[this.ticks.length - 1] - this.ticks[0])) },
    segment(a, b) {
      return { left: this.pos(Math.min(a, b)), right: 'calc(100% - ' + this.pos(Math.max(a, b)) + ')' }
    }
  }
}
</script>
