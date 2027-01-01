/**
 * [INPUT]: 页脚中的创站年和浏览器时钟。
 * [OUTPUT]: 当前版权年段。
 * [POS]: 供主页、关于页与历史文章独立加载。
 * [PROTOCOL]: Update this header on change, then check AGENTS.md
 */
(() => {
    const label = document.querySelector('footer [data-copyright-year]');
    if (!label) return;
    const start = Number(label.textContent);
    const year = new Date().getFullYear();
    if (year > start) label.textContent = `${start}–${year}`;
})();
