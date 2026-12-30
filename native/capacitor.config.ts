import type { CapacitorConfig } from '@capacitor/cli';

// Kanagawa native base, built fresh from the MIKATA flight checklist
// (2026-12-24) — NOT copied from another university's native dir.
// Values aligned with the device-proven Sophia config by the native audit
// (audit_native_vs_sophia.py); appId/appName/background are Kanagawa's own.
// NOTE: appId 'com.kanagawa.mikata'. App name and theme colour were
// DECIDED 2026-12-29 by Yasuhiro: name 「神奈川大生のミカタ」, official
// Kanagawa University Proud Blue #1E4294 (splash deep #063291).
const config: CapacitorConfig = {
  appId: 'com.kanagawa.mikata',
  appName: '神奈川大生のミカタ',
  webDir: 'www',
  // WebView background = splash deep colour (#063291, sampled from the
  // approved splash image; the same colour the web critical-bg uses);
  // without this the default background flashes between the launch
  // illustration and first web paint.
  // Theme colour: Kanagawa University official Proud Blue #1E4294.
  backgroundColor: '#063291',
  plugins: {
    // Splash hold: keep the native launch illustration up until the web
    // splash releases it (SplashScreen.hide in the web layer).
    // launchShowDuration must NOT be set to 0 — 0 disables the plugin hold
    // entirely (Kwansei master43 accident). Omit the key (default 500),
    // Sophia round47 form.
    SplashScreen: {
      launchAutoHide: false,
      backgroundColor: '#063291',
      showSpinner: false,
    },
    // Native sign-in: the plugin only fetches the provider credential
    // natively; the app finishes sign-in with the Firebase JS SDK
    // (signInWithCredential) so web and native share one auth state.
    FirebaseAuthentication: {
      skipNativeAuth: true,
      providers: ['google.com', 'apple.com'],
    },
    // CapacitorHttp global patch INTENTIONALLY NOT ENABLED: enabling it
    // turns on a global fetch/XHR patch that broke Firebase Auth
    // signInWithCredential (Komazawa build 11). Direct plugin-API calls
    // need no config entry. Do not re-add this block.
  },
};

export default config;
