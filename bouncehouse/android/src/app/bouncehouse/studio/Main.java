package app.bouncehouse.studio;

import android.Manifest;
import android.app.Activity;
import android.content.*;
import android.content.pm.*;
import android.net.Uri;
import android.os.*;
import android.provider.MediaStore;
import android.util.Base64;
import android.view.*;
import android.webkit.*;
import android.widget.FrameLayout;
import java.io.*;
import java.util.*;

/* The studio is the web page in assets/web, shown full screen. This class serves those files,
   and does what a page cannot do by itself: microphone permission, picking files, saving, sharing, the back button. */
public class Main extends Activity {
  static final String HOST = "appassets.androidplatform.net", HOME = "https://" + HOST + "/index.html"; // a name reserved for files inside apps
  FrameLayout box; WebView web; ValueCallback<Uri[]> picking; PermissionRequest asking; int crashes;

  @Override public void onCreate(Bundle b) { super.onCreate(b); setVolumeControlStream(android.media.AudioManager.STREAM_MUSIC); box = new FrameLayout(this); box.setBackgroundColor(0xff240b18); setContentView(box); open(); }

  void open() {
    web = new WebView(this); web.setBackgroundColor(0xff240b18); web.setOverScrollMode(View.OVER_SCROLL_NEVER); WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setTextZoom(100); s.setSupportZoom(false);
    WebView.setWebContentsDebuggingEnabled((getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0);
    web.addJavascriptInterface(new Bridge(), "BounceApp");
    web.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) { return file(r.getUrl()); }
      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return !HOST.equals(r.getUrl().getHost()); }
      /* The page ran out of memory: start it again instead of letting the whole app close. Songs are saved as you go. */
      @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { box.removeView(v); v.destroy(); if (v == web) { web = null; asking = null; if (++crashes > 3) { finish(); return true; } open(); } return true; }
    });
    web.setWebChromeClient(new WebChromeClient() {
      @Override public void onPermissionRequest(PermissionRequest r) { runOnUiThread(() -> {
        if (!HOST.equals(r.getOrigin().getHost()) || !Arrays.equals(r.getResources(), new String[] { PermissionRequest.RESOURCE_AUDIO_CAPTURE })) { r.deny(); return; }
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) r.grant(r.getResources()); else { if (asking != null) asking.deny(); asking = r; requestPermissions(new String[] { Manifest.permission.RECORD_AUDIO }, 2); } }); }
      @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
        if (picking != null) picking.onReceiveValue(null); picking = cb; List<String> t = new ArrayList<>(); for (String a : p.getAcceptTypes()) for (String x : a.split(",")) { x = x.trim(); if (x.startsWith(".")) x = MimeTypeMap.getSingleton().getMimeTypeFromExtension(x.substring(1)); if (x != null && x.contains("/") && !t.contains(x)) t.add(x); }
        boolean video = t.size() > 0; for (String x : t) video &= x.startsWith("video/") || x.startsWith("image/");
        Intent i = new Intent(video ? Intent.ACTION_GET_CONTENT : Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType(t.size() == 1 ? t.get(0) : "*/*"); if (t.size() > 1) i.putExtra(Intent.EXTRA_MIME_TYPES, t.toArray(new String[0])); if (p.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE) i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
        try { startActivityForResult(i, 1); } catch (ActivityNotFoundException e) { picking = null; return false; } return true; }
    });
    box.addView(web, new FrameLayout.LayoutParams(-1, -1)); web.loadUrl(HOME);
  }

  static final Map<String, String> TYPES = new HashMap<>();
  static { String[] t = { "html", "text/html", "js", "text/javascript", "mjs", "text/javascript", "css", "text/css", "txt", "text/plain", "json", "application/json", "wasm", "application/wasm", "mp3", "audio/mpeg", "woff2", "font/woff2", "svg", "image/svg+xml", "png", "image/png" }; for (int i = 0; i < t.length; i += 2) TYPES.put(t[i], t[i + 1]); }
  WebResourceResponse file(Uri u) {
    String sc = u.getScheme(); if (!"https".equals(sc) && !"http".equals(sc)) return null; // blob: and data: are made by the page itself
    if (!HOST.equals(u.getHost())) return new WebResourceResponse("text/plain", "utf-8", 403, "Blocked", new HashMap<>(), new ByteArrayInputStream(new byte[0])); String p = u.getPath(); if (p == null || p.equals("/")) p = "/index.html"; String ext = p.substring(p.lastIndexOf('.') + 1), type = TYPES.containsKey(ext) ? TYPES.get(ext) : "application/octet-stream";
    try { return new WebResourceResponse(type, type.startsWith("text/") || ext.equals("json") ? "utf-8" : null, 200, "OK", Collections.singletonMap("Cache-Control", "no-cache"), getAssets().open("web" + p)); }
    catch (IOException e) { return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", new HashMap<>(), new ByteArrayInputStream(new byte[0])); }
  }

  @Override protected void onActivityResult(int q, int r, Intent d) {
    super.onActivityResult(q, r, d); if (q != 1 || picking == null) return; Uri[] l = null; if (r == RESULT_OK && d != null) { ClipData c = d.getClipData(); if (c != null && c.getItemCount() > 0) { l = new Uri[c.getItemCount()]; for (int i = 0; i < l.length; i++) l[i] = c.getItemAt(i).getUri(); } else if (d.getData() != null) l = new Uri[] { d.getData() }; } picking.onReceiveValue(l); picking = null;
  }
  @Override public void onRequestPermissionsResult(int q, String[] p, int[] g) { super.onRequestPermissionsResult(q, p, g); if (q != 2 || asking == null) return; if (g.length > 0 && g[0] == PackageManager.PERMISSION_GRANTED) asking.grant(asking.getResources()); else asking.deny(); asking = null; }
  @Override public void onBackPressed() { if (web == null) { finish(); return; } web.evaluateJavascript("!!(window.App && App.native && App.native.back())", v -> { if (!"true".equals(v)) moveTaskToBack(true); }); }
  @Override protected void onDestroy() { if (web != null) { box.removeView(web); web.destroy(); web = null; } super.onDestroy(); }

  /* Called by js/native.js. Files go to Downloads/Bouncehouse in pieces, and only appear there once complete. */
  class Bridge {
    Uri uri; OutputStream out;
    @JavascriptInterface public synchronized boolean begin(String name, String type) {
      drop(); try { ContentValues v = new ContentValues(); v.put(MediaStore.MediaColumns.DISPLAY_NAME, name); v.put(MediaStore.MediaColumns.MIME_TYPE, type); v.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/Bouncehouse"); v.put(MediaStore.MediaColumns.IS_PENDING, 1);
        uri = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v); out = getContentResolver().openOutputStream(uri); return out != null; } catch (Exception e) { drop(); return false; } }
    @JavascriptInterface public synchronized boolean write(String b64) { try { out.write(Base64.decode(b64, Base64.DEFAULT)); return true; } catch (Exception e) { drop(); return false; } }
    @JavascriptInterface public synchronized String end() { try { out.close(); out = null; ContentValues v = new ContentValues(); v.put(MediaStore.MediaColumns.IS_PENDING, 0); getContentResolver().update(uri, v, null, null); String s = uri.toString(); uri = null; return s; } catch (Exception e) { drop(); return ""; } }
    void drop() { try { if (out != null) out.close(); } catch (IOException e) { } if (uri != null) try { getContentResolver().delete(uri, null, null); } catch (Exception e) { } out = null; uri = null; }
    @JavascriptInterface public void share(String u, String type) { runOnUiThread(() -> { Uri x = Uri.parse(u); Intent i = new Intent(Intent.ACTION_SEND).setType(type).putExtra(Intent.EXTRA_STREAM, x).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION); i.setClipData(ClipData.newRawUri(null, x)); try { startActivity(Intent.createChooser(i, null)); } catch (ActivityNotFoundException e) { } }); }
    @JavascriptInterface public void awake(boolean on) { runOnUiThread(() -> { if (on) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); }); }
  }
}
