<!-- 地圖會在版面排好前就定位，寬度改變後中心會偏掉。
     這裡盯著每張地圖的大小，一有變化就通知 Leaflet 重新計算中心。 -->
<template>
  <div style="display: none"></div>
</template>

<script>
module.exports = {
  mounted() {
    const notify = () => window.dispatchEvent(new Event("resize"));
    this.sizes = new ResizeObserver(notify);
    const watched = new WeakSet();
    const findMaps = () => {
      document.querySelectorAll(".leaflet-container").forEach((map) => {
        if (!watched.has(map)) {
          watched.add(map);
          this.sizes.observe(map);
        }
      });
    };
    this.pages = new MutationObserver(findMaps);
    this.pages.observe(document.body, { childList: true, subtree: true });
    findMaps();
  },
  beforeDestroy() {
    this.pages.disconnect();
    this.sizes.disconnect();
  },
};
</script>
