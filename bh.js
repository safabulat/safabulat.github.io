/* bh.js — language + theme for every bulatapps site. Same file everywhere: edit it ONLY in
   safabulat.github.io/tools/shared/ and run sync-header.py. The choice is a cookie on bulatapps.com,
   so picking Türkçe or light on one site carries to all the others. */
(function () {
    var d = document.documentElement;
    function put(k, v) {
        document.cookie = k + '=' + v + ';path=/;max-age=31536000;samesite=lax' +
            (/(^|\.)bulatapps\.com$/.test(location.hostname) ? ';domain=bulatapps.com' : '');
    }
    function cur() { return d.dataset.theme || (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'); }
    // <picture><source media="(prefers-color-scheme: dark)"> only knows the system setting; make it follow the button.
    function pictures() {
        var t = d.dataset.theme;
        document.querySelectorAll('source[media*="prefers-color-scheme"], source[data-scheme]').forEach(function (s) {
            if (!s.dataset.scheme) s.dataset.scheme = /dark/.test(s.media) ? 'dark' : 'light';
            s.media = t ? (s.dataset.scheme === t ? 'all' : 'not all') : '(prefers-color-scheme: ' + s.dataset.scheme + ')';
        });
    }
    pictures();
    document.querySelectorAll('.theme-btn').forEach(function (b) {
        b.addEventListener('click', function () {
            var n = cur() === 'light' ? 'dark' : 'light';
            d.dataset.theme = n; put('theme', n); pictures();
        });
    });
    document.querySelectorAll('[data-lang]').forEach(function (a) {
        a.addEventListener('click', function () { put('lang', a.dataset.lang); });
    });
})();
