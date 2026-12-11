package com.saryuparivar.app;

import android.content.pm.PackageInfo;
import android.os.Bundle;
import android.webkit.WebSettings;
import androidx.activity.EdgeToEdge;
import androidx.core.content.pm.PackageInfoCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        appendAppVersionToUserAgent();
    }

    private void appendAppVersionToUserAgent() {
        try {
            if (getBridge() == null || getBridge().getWebView() == null) {
                return;
            }
            PackageInfo pInfo = getPackageManager().getPackageInfo(getPackageName(), 0);
            long versionCode = PackageInfoCompat.getLongVersionCode(pInfo);
            WebSettings settings = getBridge().getWebView().getSettings();
            String currentUa = settings.getUserAgentString();
            String marker = "SaryuParivarApp/" + versionCode;
            if (currentUa != null && !currentUa.contains(marker)) {
                settings.setUserAgentString(currentUa + " " + marker);
            }
        } catch (Exception ignored) {
            // Keep default User-Agent if package metadata lookup fails.
        }
    }
}
