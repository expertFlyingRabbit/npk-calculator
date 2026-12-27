package com.expertflyingrabbit.npk

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.view.View
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.JavascriptInterface
import org.json.JSONObject
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import java.util.concurrent.Executors

class MainActivity : Activity() {
    private lateinit var webView: WebView
    private val searchExecutor = Executors.newSingleThreadExecutor()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(applicationContext))
        }
        webView = WebView(this)
        webView.webViewClient = WebViewClient()
        with(webView.settings) {
            javaScriptEnabled = true
            domStorageEnabled = true
            cacheMode = WebSettings.LOAD_DEFAULT
            allowFileAccess = true
            allowContentAccess = false
        }
        webView.addJavascriptInterface(PythonBridge(), "NpkPython")
        webView.setBackgroundColor(0xfff5f7f2.toInt())
        webView.systemUiVisibility = View.SYSTEM_UI_FLAG_LAYOUT_STABLE
        setContentView(webView)
        webView.loadUrl("file:///android_asset/index.html")
    }

    override fun onBackPressed() {
        webView.evaluateJavascript("document.body.dataset.page === 'help'") { isHelpPage ->
            if (isHelpPage == "true") {
                webView.evaluateJavascript("showPage('mix')", null)
            } else {
                super.onBackPressed()
            }
        }
    }

    private inner class PythonBridge {
        @JavascriptInterface
        fun calculate(input: String): String {
            return Python.getInstance()
                .getModule("npk_calculator")
                .callAttr("calculate_json", input)
                .toString()
        }

        @JavascriptInterface
        fun parseLabel(input: String): String {
            return Python.getInstance()
                .getModule("npk_calculator")
                .callAttr("parse_label_json", input)
                .toString()
        }

        @JavascriptInterface
        fun searchComposition(query: String) {
            searchExecutor.execute {
                val result = try {
                    Python.getInstance()
                        .getModule("npk_calculator")
                        .callAttr("search_composition_json", query)
                        .toString()
                } catch (error: Exception) {
                    JSONObject()
                        .put("status", "search-error")
                        .put("message", error.message ?: "Network request failed")
                        .toString()
                }
                runOnUiThread {
                    webView.evaluateJavascript(
                        "window.onCompositionSearch(${JSONObject.quote(result)})",
                        null
                    )
                }
            }
        }

        @JavascriptInterface
        fun openSearch(query: String) {
            runOnUiThread {
                val intent = Intent(
                    Intent.ACTION_VIEW,
                    Uri.parse("https://html.duckduckgo.com/html/?q=" + Uri.encode(query))
                )
                startActivity(intent)
            }
        }
    }
}
