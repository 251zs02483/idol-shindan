(function () {
  // 保存済みの設定があればそれを使い、なければOSの設定に合わせる
  let saved = null;
  try { saved = localStorage.getItem("theme"); } catch (e) {}
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  const isDark = saved ? saved === "dark" : prefersDark;
  document.documentElement.dataset.theme = isDark ? "dark" : "light";

  document.addEventListener("DOMContentLoaded", function () {
    const button = document.getElementById("theme-toggle");
    if (!button) return;

    function updateLabel() {
      button.textContent =
        document.documentElement.dataset.theme === "dark" ? "☀ ライト" : "☾ ダーク";
    }
    updateLabel();

    button.addEventListener("click", function () {
      const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (e) {}
      updateLabel();
    });
  });
})();
