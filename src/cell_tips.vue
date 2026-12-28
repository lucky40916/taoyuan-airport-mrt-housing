<!-- 滑鼠移到地圖網格時，在旁邊顯示那一格的資料。
     內容由 Python 先算好（texts），這裡只負責顯示，所以不用等伺服器。 -->
<template>
  <div>
    <div v-if="lines" ref="tip" class="cell-tip" :style="{ left: left + 'px', top: top + 'px' }">
      <div v-for="(line, i) in lines" :key="i"><b v-if="i === 0">{{ line }}</b><span v-else>{{ line }}</span></div>
    </div>
  </div>
</template>

<script>
module.exports = {
  data() {
    return { lines: null, left: 0, top: 0 };
  },
  mounted() {
    this.move = (event) => {
      const box = event.target.closest ? event.target.closest(".donor-cell") : null;
      const name = box && [...box.classList].find((c) => c.startsWith("cell-"));
      const lines = name ? this.texts[name.slice(5)] : null;
      this.lines = lines || null;
      if (!lines) return;
      this.left = event.clientX + 14;
      this.top = event.clientY + 14;
      this.$nextTick(() => {
        // 太靠近畫面右邊或下面時，改放到滑鼠的另一側
        const tip = this.$refs.tip;
        if (!tip) return;
        if (event.clientX + 14 + tip.offsetWidth > window.innerWidth - 8) this.left = Math.max(8, event.clientX - tip.offsetWidth - 14);
        if (event.clientY + 14 + tip.offsetHeight > window.innerHeight - 8) this.top = Math.max(8, event.clientY - tip.offsetHeight - 14);
      });
    };
    this.hide = () => { this.lines = null; };
    document.addEventListener("mousemove", this.move);
    window.addEventListener("scroll", this.hide, true);
  },
  methods: {
    stop() {
      document.removeEventListener("mousemove", this.move);
      window.removeEventListener("scroll", this.hide, true);
    },
  },
  // 兩個名稱分別給 Vue 2 和 Vue 3
  beforeDestroy() { this.stop(); },
  beforeUnmount() { this.stop(); },
};
</script>
