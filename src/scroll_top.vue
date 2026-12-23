<!-- 換分頁時回到最上面，避免從頁尾按按鈕後，停在新分頁的中間。 -->
<template>
  <div style="display: none"></div>
</template>

<script>
module.exports = {
  watch: {
    page() {
      const toTop = () => {
        const top = document.querySelector(".topbar");
        if (top) top.scrollIntoView({ block: "start" });
      };
      toTop();
      setTimeout(toTop, 300);
    },
  },
};
</script>
