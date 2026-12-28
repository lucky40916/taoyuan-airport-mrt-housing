<!-- 地圖和圖表會在版面排好前就決定大小，之後地圖中心會偏掉，圖表會超出外框。
     這裡盯著每張地圖和每張圖表外框的大小，一有變化就通知它們重新計算。 -->
<template>
  <div style="display: none"></div>
</template>

<script>
module.exports = {
  mounted() {
    const notify = () => {
      clearTimeout(this.timer);
      this.timer = setTimeout(() => window.dispatchEvent(new Event("resize")), 120);
    };
    this.sizes = new ResizeObserver(notify);
    const watched = new WeakSet();
    const watch = (box) => {
      if (box && !watched.has(box)) {
        watched.add(box);
        this.sizes.observe(box);
      }
    };
    const findBoxes = () => {
      document.querySelectorAll(".leaflet-container").forEach(watch);
      document.querySelectorAll(".js-plotly-plot").forEach((plot) => {
        watch(plot);
        watch(plot.parentElement);
      });
    };
    this.pages = new MutationObserver(findBoxes);
    this.pages.observe(document.body, { childList: true, subtree: true });
    findBoxes();
    // 圖表可能比通知還晚準備好，所以每半秒核對一次：圖和外框寬度不同就再通知。
    // 連續 20 次都調不好就停，等寬度一致後重新計次。
    let tries = 0;
    this.check = setInterval(() => {
      const wrong = [...document.querySelectorAll(".js-plotly-plot")].some((plot) => {
        const picture = plot.querySelector(".main-svg");
        const room = plot.parentElement.clientWidth;
        return picture && room > 0 && Math.abs(picture.clientWidth - room) > 2;
      });
      if (!wrong) tries = 0;
      else if (tries < 20) {
        tries += 1;
        notify();
      }
    }, 500);
  },
  beforeDestroy() {
    clearTimeout(this.timer);
    clearInterval(this.check);
    this.pages.disconnect();
    this.sizes.disconnect();
  },
};
</script>
