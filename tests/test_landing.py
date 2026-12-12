from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


def test_marketing_landing_is_shipped_as_public_static_asset():
    with TestClient(app) as client:
        response = client.get('/static/landing.html')
        script = client.get('/static/landing.js')
        ux_script = client.get('/static/landing-ux.js')
        refine_script = client.get('/static/landing-refine.js')
        refine_css = client.get('/static/landing-refine.css')
        founder = client.get('/static/vexmera-founder.jpg')

    assert response.status_code == 200
    assert response.headers['content-type'].startswith('text/html')
    assert script.status_code == 200
    assert ux_script.status_code == 200
    assert refine_script.status_code == 200
    assert refine_css.status_code == 200
    assert founder.status_code == 200
    assert founder.content.startswith(b'\xff\xd8')
    assert len(founder.content) > 100_000
    assert 'class="founder-profile"' in script.text
    assert script.text.index('class="founder-portrait"') < script.text.index('class="founder-quote"')
    assert script.text.index('class="founder-quote"') < script.text.index('class="founder-meta"')
    html = response.text
    assert 'Vexmera — AI Marketing Officer' in html
    assert 'Kontroll före automation' in html
    assert '/static/landing.js' in html
    # The dashboard on the marketing page uses illustrative values. Keep a
    # visible demo marker in the shipped UI so example metrics cannot silently
    # turn into implied customer/live data during design iterations.
    assert 'DEMO DATA' in script.text


def test_marketing_widgets_disclose_fictional_values_in_both_languages():
    with TestClient(app) as client:
        html = client.get('/').text
        script = client.get('/static/landing.js').text

    assert '<div class="floating-card floating-two"><span data-i18n="dash.demo">DEMODATA</span>' in html
    assert '<span data-i18n="pulse.performance">Resultatpuls</span><small data-i18n="dash.demo">DEMODATA</small>' in html
    assert 'data-i18n="float.synthetic">Fiktiva exempelvärden</small>' in html
    assert 'data-i18n="dash.effect">Illustrativ effekt</span>' in html
    assert 'data-i18n="how.impact">Exempelvärde: +18 %</span>' in html
    assert '>LIVE DATA<' not in html and '<small>LIVE</small>' not in html

    for key, swedish, english in (
        ('dash.demo', 'DEMODATA', 'DEMO DATA'),
        ('float.synthetic', 'Fiktiva exempelvärden', 'Fictional example values'),
        ('dash.effect', 'Illustrativ effekt', 'Illustrative impact'),
        ('how.impact', 'Exempelvärde: +18 %', 'Example value: +18%'),
    ):
        for value in (swedish, english):
            assert f"'{key}':'{value}'" in script


def test_marketing_landing_demo_window_matches_the_current_14_day_story():
    with TestClient(app) as client:
        html = client.get('/static/landing.html').text

    assert '<div class="dash-date">14 <span data-i18n="dash.days">dagar</span></div>' in html
    assert 'de senaste 14 dagarna' in html
    assert '<span>Dag 14</span>' in html
    assert '<span>Dag 30</span>' not in html


def test_public_example_analysis_is_disclosed_and_actionable_without_login():
    with TestClient(app) as client:
        html = client.get('/').text
        script = client.get('/static/landing.js').text

    assert 'href="#produktexempel"' in html
    assert '<details class="demo-analysis">' in html
    assert 'Fiktiv demodata' in html
    assert '4,73x' in html and '3,45x' in html
    assert "'demo.analysis':" in script
    assert 'not a forecast or an executed budget change' in script


def test_marketing_landing_marks_ga4_as_current_private_beta_integration():
    with TestClient(app) as client:
        html = client.get('/static/landing.html').text

    ga4 = '<strong>GA4</strong><small data-i18n="integrations.connected">Privat beta</small>'
    assert ga4 in html
    assert '<strong>GA4</strong><small data-i18n="integrations.soon">Kommer snart</small>' not in html


def test_marketing_preview_matches_the_product_overview_and_navigation():
    with TestClient(app) as client:
        html = client.get('/static/landing.html').text
        script = client.get('/static/landing.js').text

    assert 'Beslut, signaler och nästa drag på ett ställe.' in html
    assert 'class="dash-signal-strip"' in html
    for label in ('Brief', 'Queue', 'Autopilot', 'Konkurrenter', 'Anslutningar', 'Insikter', 'Team', 'Varumärke'):
        assert label in html
        assert label in script


def test_marketing_integrations_use_brand_icons_and_outcomes_have_no_empty_icon_box():
    with TestClient(app) as client:
        icon_script = client.get('/static/landing-icon-premium.js').text
        conversion_css = client.get('/static/landing-conversion.css').text
        landing_html = client.get('/static/landing.html').text

    for icon_name in ('googleAds', 'meta', 'instagram', 'analytics', 'linkedin', 'tiktok', 'shopify'):
        assert f'icons.{icon_name} = BRAND(' in icon_script
    assert '.integration-card .vex-brand-icon' in conversion_css
    assert 'Instagram' in landing_html
    assert '<strong>Shopify</strong><small data-i18n="integrations.shopify">Förbereds · anslutning saknas</small>' in landing_html
    assert '<strong>LinkedIn Ads</strong><small data-i18n="integrations.pending">Privat beta · API-godkännande krävs</small>' in landing_html
    assert '<strong>LinkedIn</strong><small data-i18n="integrations.soon">Kommer snart</small>' not in landing_html
    assert 'html body .outcomes-section .outcome-grid article::before' in conversion_css
    assert 'html body .outcomes-section .outcome-grid article > span' in conversion_css
    assert 'content:none!important' in conversion_css


def test_marketing_hero_has_a_desktop_layout_guard_against_copy_clipping():
    with TestClient(app) as client:
        html = client.get('/static/landing.html').text

    assert 'id="hero-layout-guard"' in html
    assert '.hero-copy{min-width:0!important;max-width:690px!important}' in html
    assert 'font-size:clamp(52px,4.8vw,72px)!important' in html
    assert 'overflow:visible!important' in html


def test_marketing_landing_does_not_expose_internal_execution_controls():
    with TestClient(app) as client:
        html = client.get('/static/landing.html').text

    forbidden = (
        'VEZMORA_EXECUTION_ENABLED',
        'VEZMORA_AUTOPILOT_EXECUTION_ENABLED',
        'GOOGLE_ADS_DEVELOPER_TOKEN',
        'META_APP_SECRET',
        'OPENAI_API_KEY',
        'ads_management',
    )
    for marker in forbidden:
        assert marker not in html


def test_public_root_serves_marketing_site_and_points_ctas_to_app():
    with TestClient(app) as client:
        response = client.get('/')

    assert response.status_code == 200
    assert 'Förstå din marknadsföring.' in response.text
    assert 'id="authScreen"' not in response.text
    assert 'href="/app"' in response.text
    assert 'href="/privacy"' in response.text
    assert 'href="/terms"' in response.text
    assert '<link rel="canonical" href="https://vexmera.com/" />' in response.text
    assert '<meta name="robots" content="index,follow" />' in response.text
    assert '/static/landing-ux.css?build=' in response.text
    assert '/static/landing-refine.css?build=' in response.text
    assert '/static/landing-refine.js?build=' in response.text
    assert '/static/landing-readable.css?build=' in response.text
    assert '/static/vexmera-founder.jpg?build=' in response.text
    assert '/static/landing-section-art.js' not in response.text
    assert 'window.__VEXMERA_BUILD__=' in response.text


def test_public_privacy_policy_is_available_and_discloses_google_data_use():
    with TestClient(app) as client:
        response = client.get('/privacy')
        slash = client.get('/privacy/')

    assert response.status_code == 200
    assert slash.status_code == 200
    assert response.headers['content-type'].startswith('text/html')
    assert '<link rel="canonical" href="https://vexmera.com/privacy" />' in response.text
    assert 'Integritetspolicy' in response.text
    assert 'Google-användardata' in response.text
    assert 'Google API Services User Data Policy' in response.text
    assert 'Limited Use' in response.text
    assert 'vexmera.platform@gmail.com' in response.text
    # The policy must not leak implementation secrets or credentials.
    for marker in ('GOOGLE_ADS_DEVELOPER_TOKEN', 'META_APP_SECRET', 'OPENAI_API_KEY', 'CRON_SECRET'):
        assert marker not in response.text


def test_public_terms_page_is_available_and_links_to_privacy():
    with TestClient(app) as client:
        response = client.get('/terms')
        slash = client.get('/terms/')

    assert response.status_code == 200
    assert slash.status_code == 200
    assert response.headers['content-type'].startswith('text/html')
    assert '<link rel="canonical" href="https://vexmera.com/terms" />' in response.text
    assert 'Terms of Service' in response.text
    assert 'private beta' in response.text
    assert 'href="/privacy"' in response.text


def test_authenticated_product_shell_lives_under_app_and_is_noindex():
    with TestClient(app) as client:
        response = client.get('/app')
        slash = client.get('/app/')

    assert response.status_code == 200
    assert slash.status_code == 200
    assert 'id="authScreen"' in response.text
    assert '/static/app.js?build=' in response.text
    assert '<meta name="robots" content="noindex,nofollow" />' in response.text
    assert response.headers['x-robots-tag'] == 'noindex, nofollow'
    assert 'Förstå din marknadsföring.' not in response.text


def test_product_shell_hidden_state_cannot_be_overridden_by_mobile_responsive_css():
    with TestClient(app) as client:
        response = client.get('/app')

    assert response.status_code == 200
    assert 'id="appShell" class="shell hidden"' in response.text
    assert 'id="app-shell-hidden-guard"' in response.text
    assert '#appShell.hidden{display:none!important}' in response.text


def test_legacy_product_return_links_are_forwarded_to_app():
    with TestClient(app, follow_redirects=False) as client:
        reset = client.get('/?reset=abc123')
        invite = client.get('/?invite=invite123')
        billing = client.get('/?billing=success&session_id=cs_test_123')

    assert reset.status_code == 302
    assert reset.headers['location'] == '/app?reset=abc123'
    assert invite.status_code == 302
    assert invite.headers['location'] == '/app?invite=invite123'
    assert billing.status_code == 302
    assert billing.headers['location'] == '/app?billing=success&session_id=cs_test_123'


def test_search_engine_files_publish_public_marketing_and_legal_pages_only():
    with TestClient(app) as client:
        robots = client.get('/robots.txt')
        sitemap = client.get('/sitemap.xml')

    assert robots.status_code == 200
    assert 'Allow: /privacy' in robots.text
    assert 'Allow: /terms' in robots.text
    assert 'Disallow: /app' in robots.text
    assert 'Disallow: /api/' in robots.text
    assert 'Sitemap: https://vexmera.com/sitemap.xml' in robots.text

    assert sitemap.status_code == 200
    assert sitemap.headers['content-type'].startswith('application/xml')
    assert '<loc>https://vexmera.com/</loc>' in sitemap.text
    assert '<loc>https://vexmera.com/privacy</loc>' in sitemap.text
    assert '<loc>https://vexmera.com/terms</loc>' in sitemap.text
    assert '<loc>https://vexmera.com/app</loc>' not in sitemap.text
