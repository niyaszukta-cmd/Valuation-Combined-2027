#!/usr/bin/env python3
"""
patch_screener.py — merge the Valuation Desk into the NYZTrade screener.

    python3 patch_screener.py <your screener .py> [-o merged_app.py]

Written as a patcher rather than a finished file on purpose. The screener
carries the 8,000-stock INDIAN_STOCKS dictionary, and the copies shared in
chat have had it stripped out. Editing your own file in place is the only way
the merge does not cost you the stock universe.

Every edit is anchored on text rather than line numbers, and each one is
asserted, so a file this was not written for fails loudly instead of being
quietly half-patched. Running it twice on the same file is refused.

What it changes, and nothing else:

  1. The login. check_password() held three usernames and their passwords as
     a literal in the source; on a public GitHub repository, which is how
     Streamlit Cloud deploys, those were readable by anyone. It is replaced by
     the Razorpay gate in nyz_access.py.

  2. Sign out. The old Logout button cleared session_state, which with the new
     gate would not have signed anybody out: the licence token lives in the
     browser and would have been read straight back on the next run.

  3. Two more valuation methods. Industry P/E, and EV/EBITDA — whose helper,
     fv_ev_ebitda, was already written at line ~3375 and simply never wired in.
     Seven methods become nine.

  4. The industry picker. One flat list of database categories becomes sector
     then industry, over the 52 benchmarked rows in nyz_bench.py, with the
     stock's own category mapped onto it automatically.

  5. A bug in the target multiples. They were created with both key= and
     value=, so after the first render Streamlit served the stored value and
     ignored value= — changing the industry left the old multiples on screen.
     Since the whole point of choosing an industry is that its multiples
     follow, they are now rewritten when the industry changes.
"""
import argparse
import ast
import os
import re
import sys

MARK = "# >>> NYZ MERGE"


# ---------------------------------------------------------------------------
# Added to the mode list
# ---------------------------------------------------------------------------
OLD_MODES = '''    MODE_OPTIONS = [
        "🎯 Industry Screener",
        "📅 Earnings + Value Screener",
        "📰 News Sentiment Screener",
        "🔍 LQ Lens Screener",
        "🧮 Manual Valuation",
        "📈 Individual Analysis",
        "📊 Industry Explorer"
    ]'''

NEW_MODES = '''    MODE_OPTIONS = [
        "🎯 Industry Screener",
        "📅 Earnings + Value Screener",
        "📰 News Sentiment Screener",
        "🔍 LQ Lens Screener",
        "🧮 Manual Valuation",
        "📈 Individual Analysis",
        "📊 Industry Explorer",
        "🎬 Video Tutorials",
    ]'''


# ---------------------------------------------------------------------------
# The config block and the player, inserted straight after the access gate
# ---------------------------------------------------------------------------
VIDEO_BLOCK = '''

# ============================================================================
# VIDEO TUTORIALS
# ----------------------------------------------------------------------------
# Up to three chapters, played from VEED, the same arrangement as the HedGEX
# course. Nothing is uploaded to or stored by this app, so there is no file
# size limit, no storage cost, and no video traffic through Streamlit.
#
# TO ADD A CHAPTER: open the video on VEED, Share -> Embed, and paste what it
# gives you into "embed" below. The plain link works and so does the whole
# <iframe> block; only the video id is read out of it. That matters, because
# the iframe VEED hands you is full of double quotes, and pasting it into a
# double-quoted Python string breaks the file. This is the trap the HedGEX
# config had to warn about in a comment; here it simply cannot happen.
#
# Leave "embed" empty and the chapter is skipped rather than shown blank, so
# chapters can go up one at a time.
#
# These live in the file rather than in an admin screen on purpose: Streamlit
# Cloud gives an app no disk that survives a restart, so anything saved from
# inside the app would disappear the next time it went to sleep.
# ============================================================================
NYZ_VIDEOS = [
    {
        "title":  "1 · Getting started",
        "desc":   "What the platform does, and how to move around it",
        "topics": [
            "The eight modes, and what each one is for",
            "Reading a screener result",
        ],
        "embed":  "",          # <- paste the VEED link here
        "height": 520,         # player height in pixels
    },
    {
        "title":  "2 · Screening",
        "desc":   "Finding candidates worth a closer look",
        "topics": [
            "Industry and earnings screens",
            "Breakouts on the hourly and 15-minute charts",
        ],
        "embed":  "",
        "height": 520,
    },
    {
        "title":  "3 · Valuation",
        "desc":   "Putting a number on a company, nine ways",
        "topics": [
            "Choosing a sector and industry, and what the multiples mean",
            "Reading the spread between the methods",
        ],
        "embed":  "",
        "height": 520,
    },
]

# VEED gives out links in several shapes, and people paste the whole iframe as
# often as the bare link. Read the id out of whatever arrives and build the
# player here rather than injecting the pasted HTML. That sidesteps the quoting
# trap above, and it lets the player be responsive, which VEED's own iframe --
# a fixed 744x504 -- is not: on a phone that fixed width runs off the screen.
_VEED_URL_ID = re.compile(
    r"veed\\.io/(?:embed|view|watch|v)/([A-Za-z0-9_-]{6,64})")
_VEED_BARE_ID = re.compile(r"^[A-Za-z0-9_-]{6,64}$")


def _veed_id(raw):
    """The VEED video id, from a link, an <iframe> block, or a bare id."""
    raw = (raw or "").strip()
    if not raw:
        return None
    found = _VEED_URL_ID.search(raw)
    if found:
        return found.group(1)
    return raw if _VEED_BARE_ID.match(raw) else None


def render_video(video):
    """
    One player, sized to the column it lands in.

    The outer box is a fixed height because a Streamlit component cannot
    measure itself. Inside it the player keeps VEED's 744x504 shape and shrinks
    to fit a narrow screen, so it is never cut off on a phone.
    """
    vid = _veed_id(video.get("embed"))
    if not vid:
        st.warning("This chapter has no video link yet.")
        return
    height = int(video.get("height") or 520)

    # Deliberately not html.escape: a function in this file already binds the
    # name "html" locally, and importing the module alongside it is the kind of
    # thing that reads fine now and surprises someone later. The title only has
    # to survive being an HTML attribute.
    safe_title = (str(video.get("title") or "Tutorial")
                  .replace("&", "and").replace('"', "")
                  .replace("<", "").replace(">", ""))

    src = ("https://www.veed.io/embed/" + vid +
           "?watermark=0&color=&sharing=0&title=1")

    st.components.v1.html(
        '<div style="height:%dpx;display:flex;align-items:center;'
        'justify-content:center;">'
        '<div style="position:relative;height:100%%;aspect-ratio:744/504;'
        'max-width:100%%;border-radius:14px;overflow:hidden;background:#0f0f1a;'
        'box-shadow:0 18px 44px -28px rgba(0,0,0,.55);">'
        '<iframe src="%s" title="%s" '
        'style="position:absolute;inset:0;width:100%%;height:100%%;border:0;" '
        'allow="autoplay; fullscreen; picture-in-picture" '
        'allowfullscreen webkitallowfullscreen mozallowfullscreen></iframe>'
        '</div></div>' % (height, src, safe_title),
        height=height + 8, scrolling=False)
'''


# ---------------------------------------------------------------------------
# The screen itself, inserted before the footer
# ---------------------------------------------------------------------------
# The mode chain ends with an else: that draws the welcome screen, so a new
# branch has to go in ahead of it. Putting it before the footer instead, which
# is the obvious-looking spot, lands it after the else and will not compile.
OLD_FOOTER = """    else:
        # Welcome screen
        st.markdown('''
        <div class="welcome-section">"""

NEW_FOOTER = '''    elif mode == "🎬 Video Tutorials":

        st.markdown("### 🎬 Video Tutorials")
        st.caption("Recorded walkthroughs of the platform. Hosted on VEED, so "
                   "nothing is stored or streamed from this app.")

        _ready = [v for v in NYZ_VIDEOS if _veed_id(v.get("embed"))]

        if not _ready:
            st.info(
                "**No chapters added yet.**  \\n"
                "Open this app's .py file, find **NYZ_VIDEOS** near the top, "
                "and paste a VEED link into each chapter's `embed` field. The "
                "chapters appear here as soon as you do."
            )
        else:
            _tabs = st.tabs([v.get("title") or ("Chapter %d" % (i + 1))
                             for i, v in enumerate(_ready)])
            for _tab, _v in zip(_tabs, _ready):
                with _tab:
                    if _v.get("desc"):
                        st.markdown("**" + str(_v["desc"]) + "**")
                    render_video(_v)
                    _topics = [t for t in (_v.get("topics") or [])
                               if str(t).strip()]
                    if _topics:
                        st.markdown("**What this chapter covers**")
                        st.markdown("\\n".join("- " + str(t) for t in _topics))

        with st.expander("How to add or change a chapter"):
            st.markdown(
                "1. Open the video on **VEED.io**\\n"
                "2. Click **Share -> Embed** and copy either the link or the "
                "whole `<iframe ...>` block\\n"
                "3. In this app's .py file, find **NYZ_VIDEOS** near the top\\n"
                "4. Paste it into that chapter's `embed` field, between the "
                "quotes\\n"
                "5. Save and commit; Streamlit Cloud redeploys on its own\\n\\n"
                "Either form works, so the quoting does not have to be exact: "
                "the video id is pulled out of whatever is pasted. Leave a "
                "chapter's `embed` empty and it is skipped rather than shown "
                "blank."
            )

    else:
        # Welcome screen
        st.markdown(\'\'\'
        <div class="welcome-section">'''


# ---------------------------------------------------------------------------
# 1. The access gate
# ---------------------------------------------------------------------------
OLD_GATE_HEAD = "def check_password():"
OLD_GATE_TAIL = """if not check_password():
    st.stop()"""

NEW_GATE = MARK + """ 1/5: access gate <<<
# ============================================================================
# ACCESS GATE
# ----------------------------------------------------------------------------
# This was check_password(), which carried three usernames and their passwords
# as a literal in this file. Streamlit Cloud deploys from GitHub, so on a
# public repository those logins were readable by anyone who found it.
#
# Access now runs through nyz_access: a real Razorpay payment, verified
# server-side against the Razorpay API, with a signed token kept in the
# browser. Nothing below this line runs until that check passes, so an unpaid
# visitor never even builds the stock database.
# ============================================================================
from nyz_access import (require_access, config as nyz_config, sign_out,
                        _account_lines)

BUYER = require_access()
NYZ_CFG = nyz_config()
""" + VIDEO_BLOCK


# ---------------------------------------------------------------------------
# 2. Sign out
# ---------------------------------------------------------------------------
OLD_SIDEBAR = """        st.markdown("### 🔐 Account")
        st.markdown(f"**User:** {st.session_state.get('authenticated_user', 'Guest').title()}")

        if st.button("🚪 Logout", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()"""

NEW_SIDEBAR = MARK + """ 2/5: account box <<<
        st.markdown("### 🔐 Account")
        st.caption(BUYER.get("email", ""))
        for _line in _account_lines(BUYER, NYZ_CFG):
            st.caption(_line)

        # Clearing session_state is not a sign-out any more. The licence token
        # lives in the browser, so the next run would read it straight back and
        # the user would never leave. sign_out() clears both, and on a paid
        # licence it also releases this device so the seat can move to another
        # machine.
        if st.button("🚪 Sign out", use_container_width=True):
            sign_out(NYZ_CFG, BUYER)"""


# ---------------------------------------------------------------------------
# 3. The industry picker and the benchmark it drives
# ---------------------------------------------------------------------------
OLD_PICKER = """        # ---- Industry + cap (auto-matched from the database when possible) ----
        industries = ["— none / use sector default —"] + sorted(get_all_categories())

        if db_hit and db_hit.get('category' if 'category' in db_hit else 'industry'):
            matched = db_hit.get('category') or db_hit.get('industry')
            if matched in industries and st.session_state.get('mv_last_match') != matched:
                st.session_state['mv_industry'] = matched
                st.session_state['mv_last_match'] = matched

        ic1, ic2 = st.columns([3, 1])
        with ic1:
            mv_industry = st.selectbox("Industry (drives the benchmark multiples)",
                                       industries, key="mv_industry")
        with ic2:
            mv_cap = st.selectbox("Cap", ["Large", "Mid", "Small"], key="mv_cap")"""

NEW_PICKER = MARK + """ 3/5: 52-industry picker <<<
        # ---- Industry + cap -------------------------------------------------
        # Picked in two steps over the 52 benchmarked industries in the
        # classification table, rather than one flat list of every database
        # category.
        # The database names far more industries than anyone holds benchmark
        # figures for, and the ones without a row of their own all resolve to
        # the same catch-all multiple: a long, precise-looking menu in which
        # most choices return the same number.
        #
        # The stock's own category is mapped onto the 52 automatically, and
        # how it matched is shown, so a stand-in is never mistaken for a
        # figure researched for that industry.
        _db_cat = (db_hit.get('category') or db_hit.get('industry')) if db_hit else None
        _auto, _how = nyz_bench.resolve(_db_cat)

        if _db_cat and st.session_state.get('mv_last_match') != _db_cat:
            st.session_state['mv_last_match'] = _db_cat
            st.session_state['mv_sector'] = nyz_bench.IND_SECTOR[_auto]
            st.session_state['mv_industry'] = _auto
            st.session_state['mv_bench_dirty'] = True

        st.session_state.setdefault('mv_sector', nyz_bench.DEFAULT_SECTOR)
        st.session_state.setdefault('mv_industry', nyz_bench.DEFAULT_INDUSTRY)

        ic1, ic2, ic3 = st.columns([2, 2, 1])
        with ic1:
            mv_sector = st.selectbox("Sector", nyz_bench.SECTOR_ORDER,
                                     key="mv_sector")
        with ic2:
            _inds = nyz_bench.industries_in(mv_sector)
            # Changing sector leaves the old industry behind, which is no
            # longer one of the options; fall to the first of the new set.
            if st.session_state.get('mv_industry') not in _inds:
                st.session_state['mv_industry'] = _inds[0]
                st.session_state['mv_bench_dirty'] = True
            mv_industry = st.selectbox("Industry (drives the benchmark multiples)",
                                       _inds, key="mv_industry")
        with ic3:
            mv_cap = st.selectbox("Cap", ["Large", "Mid", "Small"], key="mv_cap")

        if _db_cat and _how != "exact":
            _note = {
                "alias": f"Its database category is “{_db_cat}”, which is this "
                         f"industry under another name.",
                "close": f"Its database category is “{_db_cat}”, which has no "
                         f"benchmark of its own. **{mv_industry}** is the "
                         f"closest match, so treat the multiples as a "
                         f"stand-in.",
                "default": f"Its database category is “{_db_cat}”, which has no "
                           f"benchmark of its own and nothing close. The "
                           f"multiples below are the catch-all — set them "
                           f"yourself.",
            }.get(_how)
            if _note:
                (st.caption if _how == "alias" else st.warning)(_note)"""


OLD_BENCH = """        ind_key = None if mv_industry.startswith("—") else mv_industry
        try:
            bench = get_industry_benchmarks(ind_key or 'Other', mv_cap)
        except Exception:
            bench = {'pe': 18.0, 'pb': 2.5, 'ev_ebitda': 12.0, 'roe': 15.0}

        bsrc = "peer average" if bench.get('pe_source') == 'peer' else "pre-fed benchmark"
        st.info(f"📚 **{ind_key or 'Sector default'}** ({mv_cap} cap) — "
                f"P/E **{bench.get('pe', 0):.1f}** · P/B **{bench.get('pb', 0):.1f}** · "
                f"Target ROE **{bench.get('roe', 0):.1f}%**  ·  source: {bsrc}")"""

NEW_BENCH = MARK + """ 3b/5: benchmark from the 52 <<<
        # The screeners keep their own get_industry_benchmarks() lookup over
        # the 8,000-stock universe. This mode reads the curated table instead,
        # so changing it here cannot change screening results.
        ind_key = mv_industry
        bench = nyz_bench.benchmark(mv_industry, mv_cap)
        _sec_pe = nyz_bench.sector_pe(mv_industry, mv_cap)

        _vs = ""
        if _sec_pe and abs(bench['pe'] - _sec_pe) / _sec_pe >= 0.15:
            _vs = (f"  ·  {abs(bench['pe'] - _sec_pe) / _sec_pe * 100:.0f}% "
                   f"{'above' if bench['pe'] > _sec_pe else 'below'} its sector "
                   f"average of {_sec_pe:.1f}x")
        st.info(f"📚 **{mv_industry}** · {bench['sector']} · {mv_cap} cap — "
                f"P/E **{bench['pe']:.1f}** · P/B **{bench['pb']:.2f}** · "
                f"EV/EBITDA **{bench['ev_ebitda']:.1f}**{_vs}  \\n"
                f"Source: {nyz_bench.SOURCE_LABEL[bench['source']]}. Starting "
                f"points, not truth — override them below.")

        # The target multiples below are created with key= AND value=. Once a
        # key exists in session_state Streamlit serves the stored value and
        # ignores value=, so without this the multiples stayed on whatever the
        # first industry put there and picking a new industry changed nothing.
        if st.session_state.pop('mv_bench_dirty', False):
            st.session_state['mv_t_pe'] = float(bench['pe'])
            st.session_state['mv_t_ind_pe'] = float(bench['pe'])
            st.session_state['mv_t_fpe'] = float(round(bench['pe'] * 0.95, 1))
            st.session_state['mv_t_pb'] = float(bench['pb'])
            st.session_state['mv_t_ev'] = float(bench['ev_ebitda'])"""


# ---------------------------------------------------------------------------
# 4. EBITDA and net debt, so EV/EBITDA has something to work with
# ---------------------------------------------------------------------------
OLD_INPUTS = """        with a3:
            mv_bvps = st.number_input("Book Value / share (₹)", min_value=0.0, step=1.0,
                                      format="%.2f", key="mv_bvps_in")
            mv_dps = st.number_input("Dividend / share (₹)", min_value=0.0, step=0.5,
                                     format="%.2f", key="mv_dps_in")"""

NEW_INPUTS = MARK + """ 4/5: EBITDA and net debt <<<
        with a3:
            mv_bvps = st.number_input("Book Value / share (₹)", min_value=0.0, step=1.0,
                                      format="%.2f", key="mv_bvps_in")
            mv_dps = st.number_input("Dividend / share (₹)", min_value=0.0, step=0.5,
                                     format="%.2f", key="mv_dps_in")

        # EV/EBITDA is the one method here that works on the whole business
        # rather than per share, so it needs company-level figures. Both are in
        # ₹ Crore, like the share count above.
        b1, b2 = st.columns(2)
        with b1:
            mv_ebitda = st.number_input("EBITDA (₹ Cr)", min_value=0.0, step=10.0,
                                        format="%.1f", key="mv_ebitda_in",
                                        help="Operating profit before depreciation, "
                                             "interest and tax. Needed for EV/EBITDA.")
        with b2:
            mv_ndebt = st.number_input("Net debt (₹ Cr)", step=10.0, format="%.1f",
                                       key="mv_ndebt_in",
                                       help="Debt minus cash. Negative if the company "
                                            "holds more cash than debt. Skipping this "
                                            "is what overvalues leveraged companies.")"""


# ---------------------------------------------------------------------------
# 5. Target multiples for the two new methods
# ---------------------------------------------------------------------------
OLD_TARGETS = """        with h4:
            t_peg = st.number_input("Target PEG", min_value=0.0, value=1.0, step=0.1,
                                    format="%.2f", key="mv_t_peg",
                                    help="PEG of 1 means paying a P/E equal to "
                                         "the growth rate")"""

NEW_TARGETS = MARK + """ 5/5: targets for the two new methods <<<
        with h4:
            t_peg = st.number_input("Target PEG", min_value=0.0, value=1.0, step=0.1,
                                    format="%.2f", key="mv_t_peg",
                                    help="PEG of 1 means paying a P/E equal to "
                                         "the growth rate")

        g1, g2 = st.columns(2)
        with g1:
            t_ind_pe = st.number_input(
                "Industry P/E", min_value=0.0,
                value=float(round(bench['pe'], 1)), step=0.5, format="%.1f",
                key="mv_t_ind_pe",
                help="What the peer group trades at, as against your own target "
                     "above. Keeping the two apart shows whether your view "
                     "differs from the market's.")
        with g2:
            t_ev = st.number_input(
                "Target EV/EBITDA", min_value=0.0,
                value=float(round(bench['ev_ebitda'], 1)), step=0.5, format="%.1f",
                key="mv_t_ev",
                help="Compares businesses with different debt loads on equal "
                     "terms. Ignores capex, so it flatters companies that must "
                     "keep spending to stand still.")"""


# ---------------------------------------------------------------------------
# 6. The nine methods
# ---------------------------------------------------------------------------
OLD_METHODS = """            methods = {
                "P/E (reported EPS)":     fv_pe(mv_eps, t_pe),
                "Forward P/E (est. EPS)": fv_forward_pe(mv_fwd_eps, t_fwd_pe),
                "P/B":                    fv_pb(mv_bvps, t_pb),
                "PEG-implied P/E":        fv_peg(mv_eps, eps_growth, t_peg),
                "Graham Number":          fv_graham(mv_eps, mv_bvps),
                "Earnings Power":         fv_earnings_power(mv_eps, mv_disc),
                "Dividend Discount":      (fv_ddm(mv_dps, mv_disc, mv_div_g)
                                           if ddm_ok else None),
            }"""

NEW_METHODS = MARK + """ 6/5: nine methods <<<
            methods = {
                "P/E (reported EPS)":     fv_pe(mv_eps, t_pe),
                "Industry P/E":           fv_pe(mv_eps, t_ind_pe),
                "Forward P/E (est. EPS)": fv_forward_pe(mv_fwd_eps, t_fwd_pe),
                "P/B":                    fv_pb(mv_bvps, t_pb),
                "EV / EBITDA":            fv_ev_ebitda(mv_ebitda, t_ev,
                                                       mv_ndebt, mv_shares),
                "PEG-implied P/E":        fv_peg(mv_eps, eps_growth, t_peg),
                "Graham Number":          fv_graham(mv_eps, mv_bvps),
                "Earnings Power":         fv_earnings_power(mv_eps, mv_disc),
                "Dividend Discount":      (fv_ddm(mv_dps, mv_disc, mv_div_g)
                                           if ddm_ok else None),
            }"""


OLD_WEIGHTS = """            DEFAULT_W = {
                "P/E (reported EPS)": 30, "Forward P/E (est. EPS)": 20,
                "P/B": 18, "PEG-implied P/E": 10, "Graham Number": 8,
                "Earnings Power": 7, "Dividend Discount": 7,
            }"""

NEW_WEIGHTS = MARK + """ 7/5: weights across nine <<<
            # Spread across nine rather than seven. Earnings-based methods
            # still carry the most; Graham and the dividend model stay as
            # checks on the others rather than drivers. blend_valuations()
            # renormalises over whichever methods produced a value, so a
            # method that cannot compute drops out instead of dragging the
            # blend toward zero. Every weight is adjustable on screen.
            DEFAULT_W = {
                "P/E (reported EPS)": 20, "Industry P/E": 15,
                "Forward P/E (est. EPS)": 14, "P/B": 13,
                "EV / EBITDA": 12, "PEG-implied P/E": 8,
                "Graham Number": 7, "Earnings Power": 6,
                "Dividend Discount": 5,
            }"""


# ---------------------------------------------------------------------------
# 7. The staleness signature has to cover the new inputs
# ---------------------------------------------------------------------------
OLD_SIG = """        current_sig = (mv_price, mv_eps, mv_fwd_eps, mv_bvps, mv_dps,
                       t_pe, t_fwd_pe, t_pb, t_peg, mv_disc, mv_div_g,
                       ind_key, mv_cap)"""

NEW_SIG = MARK + """ 8/5: signature covers the new inputs <<<
        # Without the new fields in here, editing EBITDA, net debt or either
        # new target would leave a stale result on screen with no warning.
        current_sig = (mv_price, mv_eps, mv_fwd_eps, mv_bvps, mv_dps,
                       mv_ebitda, mv_ndebt, mv_shares,
                       t_pe, t_ind_pe, t_fwd_pe, t_pb, t_peg, t_ev,
                       mv_disc, mv_div_g, ind_key, mv_cap)"""


# ---------------------------------------------------------------------------
# 8. Prefill the two new fields
# ---------------------------------------------------------------------------
OLD_PREFILL = """                    st.session_state['mv_prefill_note'] = (
                        f"Prefilled from {f.get('name', mv_ticker)}")"""

NEW_PREFILL = MARK + """ 9/5: prefill EBITDA and net debt <<<
                    # EBITDA arrives in rupees; this app works in Crore.
                    try:
                        if f.get('ebitda'):
                            st.session_state['mv_ebitda_in'] = round(
                                float(f['ebitda']) / 1e7, 1)
                    except Exception:
                        pass

                    # Net debt is not reported directly, but enterprise value
                    # is market cap plus net debt, so the difference gives it.
                    try:
                        ev, mcap = f.get('enterprise_value'), f.get('market_cap')
                        if ev and mcap:
                            st.session_state['mv_ndebt_in'] = round(
                                (float(ev) - float(mcap)) / 1e7, 1)
                    except Exception:
                        pass

                    st.session_state['mv_prefill_note'] = (
                        f"Prefilled from {f.get('name', mv_ticker)}")"""


OLD_DEFAULTS = """        _MV_DEFAULTS = {
            'mv_price_in': 0.0, 'mv_shares_in': 0.0, 'mv_eps_in': 0.0,
            'mv_fwd_eps_in': 0.0, 'mv_bvps_in': 0.0, 'mv_dps_in': 0.0,
        }"""

NEW_DEFAULTS = MARK + """ 10/5: seed the new fields <<<
        _MV_DEFAULTS = {
            'mv_price_in': 0.0, 'mv_shares_in': 0.0, 'mv_eps_in': 0.0,
            'mv_fwd_eps_in': 0.0, 'mv_bvps_in': 0.0, 'mv_dps_in': 0.0,
            'mv_ebitda_in': 0.0, 'mv_ndebt_in': 0.0,
        }"""


OLD_IMPORT = "import streamlit as st\nimport yfinance as yf"
NEW_IMPORT = ("import streamlit as st\nimport yfinance as yf\n"
              "import nyz_bench            " + MARK + " shared industry table <<<")


EDITS = [
    ("imports", OLD_IMPORT, NEW_IMPORT),
    ("sidebar account box", OLD_SIDEBAR, NEW_SIDEBAR),
    ("widget defaults", OLD_DEFAULTS, NEW_DEFAULTS),
    ("prefill", OLD_PREFILL, NEW_PREFILL),
    ("industry picker", OLD_PICKER, NEW_PICKER),
    ("benchmark lookup", OLD_BENCH, NEW_BENCH),
    ("EBITDA + net debt inputs", OLD_INPUTS, NEW_INPUTS),
    ("target multiples", OLD_TARGETS, NEW_TARGETS),
    ("staleness signature", OLD_SIG, NEW_SIG),
    ("method list", OLD_METHODS, NEW_METHODS),
    ("method weights", OLD_WEIGHTS, NEW_WEIGHTS),
    ("mode list", OLD_MODES,
     MARK + " 12/5: video tutorials mode <<<\n" + NEW_MODES),
    ("video tutorials screen", OLD_FOOTER,
     MARK + " 13/5: video tutorials screen <<<\n" + NEW_FOOTER),
]





# ---------------------------------------------------------------------------
# 10. Two stray strings that Streamlit was printing on every screen
# ---------------------------------------------------------------------------
OLD_STRAY = '"""\nIndian Stocks Database\nGenerated from stocks_universe_categorized_enhanced.csv\nTotal Categories: 117\nTotal Stocks: 8984\n"""\n\n"""\nIndian Stocks Database\nGenerated from stocks_universe_categorized_enhanced.csv\nTotal Categories: 117\nTotal Stocks: 8984\n"""'

NEW_STRAY = MARK + " 14/5: stop printing the header twice <<<\n" + "# Indian Stocks Database, generated from\n# stocks_universe_categorized_enhanced.csv.\n#\n# These were two bare strings. A bare string in the body of a Streamlit\n# script is an expression, and Streamlit's magic writes any top-level\n# expression to the page, so both were printed on every screen in every\n# mode. The second is a copy of the first, from a regeneration of the\n# database. As comments they stay out of the page.\n#\n# The counts are written by hand rather than computed, so they drift from\n# the dictionary as soon as it changes. Trust len(INDIAN_STOCKS).\n#   Total Categories: 117\n#   Total Stocks: 8984"

EDITS.append(("stray printed strings", OLD_STRAY, NEW_STRAY))


# ---------------------------------------------------------------------------
# Folding the two helper modules into the one file
# ---------------------------------------------------------------------------
# The output is a single app.py because that is what gets deployed: one file
# to upload, one file to roll back. nyz_access.py and nyz_bench.py stay as
# separate sources here, because 1,300 lines of gate and benchmark code
# embedded in this patcher would be unreadable, but they are folded in rather
# than imported.
#
# Checked before writing this: the three files share no top-level name, so
# nothing shadows anything. nyz_access already imports html as _html, which is
# what keeps it clear of the local "html" variable in the screener.

# Imports nyz_access needs that the screener does not already have. "time",
# "datetime" and "timedelta" are left out: the screener imports them already.
EXTRA_IMPORTS = """import base64
import hashlib
import hmac
import html as _html
import json
import os
import tempfile
from datetime import timezone
from pathlib import Path
import requests
import streamlit.components.v1 as components"""


def _strip_module_docstring(src):
    """Drop a module's opening docstring; its text is about the module, not
    about the file it is being folded into."""
    tree = ast.parse(src)
    if (tree.body and isinstance(tree.body[0], ast.Expr)
            and isinstance(tree.body[0].value, ast.Constant)
            and isinstance(tree.body[0].value.value, str)):
        end = tree.body[0].end_lineno
        return "\n".join(src.split("\n")[end:]).lstrip("\n")
    return src


def _strip_imports(src):
    """Drop top-level imports; they are hoisted to the head of the file."""
    tree = ast.parse(src)
    drop = set()
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            drop.update(range(node.lineno, node.end_lineno + 1))
    return "\n".join(line for n, line in enumerate(src.split("\n"), 1)
                      if n not in drop)


def inline_modules(out, here):
    """Replace the two imports with the modules' own source."""
    bench_path = os.path.join(here, "nyz_bench.py")
    access_path = os.path.join(here, "nyz_access.py")
    for path in (bench_path, access_path):
        if not os.path.exists(path):
            sys.exit(f"Needed beside this script but not found: "
                     f"{os.path.basename(path)}")

    bench = _strip_imports(_strip_module_docstring(
        open(bench_path, encoding="utf-8").read()))
    access = _strip_imports(_strip_module_docstring(
        open(access_path, encoding="utf-8").read()))

    # the import line the patch added, and the one it added for the gate
    out = out.replace(
        "import nyz_bench            " + MARK + " shared industry table <<<",
        EXTRA_IMPORTS + "\n" + MARK + " nyz_access and nyz_bench imports <<<", 1)
    out = out.replace(
        "from nyz_access import (require_access, config as nyz_config, sign_out,\n"
        "                        _account_lines)\n",
        MARK + """ nyz_bench, folded in <<<
# ===========================================================================
# INDUSTRY CLASSIFICATION  (was nyz_bench.py)
# ===========================================================================
""" + bench + "\n\n" + MARK + """ nyz_access, folded in <<<
# ===========================================================================
# ACCESS CONTROL  (was nyz_access.py)
#
# Verifies the Razorpay payment and keeps a signed licence token in the
# browser. The key secret is never read from this file; it comes from
# Streamlit Secrets at run time.
# ===========================================================================
""" + access + """

nyz_config = config
""", 1)

    # the patched code calls these through the module name
    for name in ("resolve", "IND_SECTOR", "SECTOR_ORDER", "DEFAULT_SECTOR",
                 "DEFAULT_INDUSTRY", "industries_in", "benchmark", "sector_pe",
                 "SOURCE_LABEL", "BENCH_FULL", "SECTOR_AVG", "FALLBACK"):
        out = out.replace("nyz_bench." + name, name)
    return out


def _pattern(block):
    """
    A regex for an exact block of source, but tolerant of trailing whitespace
    at the end of each line. Editors strip it, so an anchor copied out of one
    file and matched against another fails on invisible characters that make
    no difference to Python.
    """
    return re.compile(
        r"[ \t]*\n".join(re.escape(ln.rstrip()) for ln in block.split("\n")))


def _count(src, block):
    return len(_pattern(block).findall(src))


def _sub(src, block, new):
    return _pattern(block).sub(lambda _m: new, src, count=1)


def replace_gate(src):
    """The login is a whole block, so it is cut by its two ends."""
    i = src.index(OLD_GATE_HEAD)
    j = src.index(OLD_GATE_TAIL) + len(OLD_GATE_TAIL)
    return src[:i] + NEW_GATE + src[j:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="your screener .py, with the stock list in it")
    ap.add_argument("-o", "--out", default="app.py")
    ap.add_argument("--modules", action="store_true",
                    help="keep nyz_access.py and nyz_bench.py as "
                         "separate imports instead of folding them in")
    args = ap.parse_args()

    src = open(args.source, encoding="utf-8").read()
    if MARK in src:
        sys.exit("This file has already been patched. Start from your original.")

    problems = []
    for name, old, _ in EDITS:
        n = _count(src, old)
        if n != 1:
            problems.append(f"  {name}: found {n} times, expected exactly 1")
    for name, anchor in (("login block", OLD_GATE_HEAD),
                         ("login call", OLD_GATE_TAIL)):
        if src.count(anchor) != 1:
            problems.append(f"  {name}: found {src.count(anchor)} times, expected 1")
    if problems:
        sys.exit("This does not look like the screener this patch was written "
                 "for:\n" + "\n".join(problems))

    out = replace_gate(src)
    for name, old, new in EDITS:
        out = _sub(out, old, new)

    if not args.modules:
        out = inline_modules(out, os.path.dirname(os.path.abspath(__file__)))

    compile(out, args.out, "exec")          # refuse to write something broken

    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(out)

    print(f"Wrote {args.out} ({len(out.splitlines()):,} lines)")
    print(f"  {len(EDITS) + 1} edits applied, {out.count(MARK)} marked in the file")
    print("  grep for 'NYZ MERGE' to see every one of them")
    # Comments mention the old function by name, so only live code counts.
    code = "\n".join(ln for ln in out.split("\n")
                     if not ln.lstrip().startswith("#"))
    for leftover in ("check_password", "zuktasempire", "buffett123", "nytddemo"):
        if leftover in code:
            print(f"  WARNING: {leftover!r} is still in the code")
    if args.modules:
        print("\nUpload alongside it: nyz_access.py, nyz_bench.py, "
              "requirements.txt,")
        print("and .streamlit/config.toml")
    else:
        print("  nyz_bench.py and nyz_access.py folded in; one file to deploy")
        print("\nUpload alongside it: requirements.txt and "
              ".streamlit/config.toml")


if __name__ == "__main__":
    main()
