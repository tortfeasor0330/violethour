/* WebinarKit init
   ───────────────
   ewk_v7.js runs set_wk_elements() once, at the moment it loads. In a page
   builder that injects blocks late, the widget may not exist yet — so it
   finds nothing, and the countdown sits at zero with an empty session list.

   set_wk_elements() is global and idempotent (it calls clear_wk_intervals()
   before rebuilding), so the fix is simply to call it again once the markup
   is definitely present.

   Their script must stay a plain <script src> tag: its first line reads
   document.currentScript.dataset.delay, which is null for a dynamically
   injected script — that throws, and nothing in the file gets defined. */
(function () {
  if (window.__vhWKInit) return; window.__vhWKInit = 1;


  /* ── Send registrants to OUR thank-you page ──
     After a successful registration their script calls
     wk_redirect_to_url(data.url), and data.url comes from WebinarKit's
     server — so the embed can't change it. wk_redirect_to_url is global,
     so we wrap it: if the destination is their hosted thank-you page, we
     swap in ours and carry every query parameter across (?t and ?r are
     what drive our countdown, the watch-room button and the Meta Lead
     event). Any other redirect is passed through untouched.

     SET THIS to your thank-you page. Leave it empty to disable. */
  var VH_THANKYOU_URL = 'https://www.violethour.online/thankyou';

  function patchRedirect() {
    if (!VH_THANKYOU_URL) return;
    if (typeof wk_redirect_to_url !== 'function' || window.__vhRedirect) return;
    window.__vhRedirect = 1;

    var original = wk_redirect_to_url;
    window.wk_redirect_to_url = function (url) {
      try {
        var from = new URL(url, location.href);
        if (/webinarkit\.com$/i.test(from.hostname) && from.pathname.indexOf('/webinar/thankyou/') === 0) {
          var to = new URL(VH_THANKYOU_URL);
          from.searchParams.forEach(function (v, k) { to.searchParams.set(k, v); });
          return original(to.href);
        }
      } catch (e) {
        console.warn('[WebinarKit] could not rewrite the thank-you redirect:', e);
      }
      return original(url);
    };
  }

  function start() {
    var tries = 0;
    (function go() {
      var widget = document.querySelector('[data-wk-webinar-id]');
      if (widget && typeof set_wk_elements === 'function') {
        /* Their fetch is built from wk_page_url + the page's query string.
           GoHighLevel's preview adds ?notrack=true, and that request 500s.
           Clean those keys out, keep utm_* and anything else intact.
           Only on registration pages: the thank-you page needs ?t= and ?r=. */
        try {
          if (document.querySelector('.wk_registration_form') && typeof wk_page_url === 'string') {
            var u = new URL(wk_page_url);
            ['notrack', 'save_visit', 'sv'].forEach(function (k) { u.searchParams.delete(k); });
            window.wk_page_url = u.href;
          }
        } catch (e) { console.warn('[WebinarKit] could not clean the page URL:', e); }

        try {
          set_wk_elements();
        } catch (e) {
          console.error('[WebinarKit] set_wk_elements() threw:', e);
        }
        patchRedirect();
        check();
        return;
      }
      if (++tries > 60) {                      // ~6s
        if (!widget) console.error('[WebinarKit] no [data-wk-webinar-id] element on the page');
        else console.error('[WebinarKit] ewk_v7.js did not load — set_wk_elements is undefined');
        return;
      }
      setTimeout(go, 100);
    })();
  }

  /* If the numbers are still all zero a few seconds after init, say why in
     the console rather than leaving a silently dead countdown. */
  function check() {
    setTimeout(function () {
      var t = document.querySelector('.wk_registration_timer, .wk_thank_you_timer');
      if (!t) return;
      var cells = t.querySelectorAll('.wk_timer_days, .wk_timer_hours, .wk_timer_minutes, .wk_timer_seconds');
      var allZero = cells.length && [].every.call(cells, function (c) { return c.textContent.trim() === '0'; });
      if (!allZero) return;

      if (t.classList.contains('wk_thank_you_timer')) {
        console.warn('[WebinarKit] thank-you countdown needs ?t= and ?r= in the URL. ' +
                     'Reach this page through a real registration, not a direct link.');
      } else {
        console.warn('[WebinarKit] countdown still zero. Either the API call failed ' +
                     '(check the Network tab for webinar/external/registration) or the ' +
                     'webinar has no upcoming sessions scheduled.');
      }
    }, 4000);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
