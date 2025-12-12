package com.mygdx.game

import android.os.Bundle
import com.badlogic.gdx.backends.android.AndroidApplication
import com.badlogic.gdx.backends.android.AndroidApplicationConfiguration
import com.google.android.gms.ads.MobileAds
import com.google.firebase.remoteconfig.FirebaseRemoteConfig
import com.google.firebase.remoteconfig.FirebaseRemoteConfigSettings
import com.mygdx.game.utils.AdManager
import com.mygdx.game.utils.GamePreferences
import com.mygdx.game.utils.RemoteConfigManager
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey

class AndroidLauncher : AndroidApplication() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        // Initialize Firebase and Ads
        // Note: In a real app, you might want to initialize these asynchronously or with consent forms
        MobileAds.initialize(this) {}
        
        val config = AndroidApplicationConfiguration()
        initialize(MyGame(AndroidAdManager(), AndroidRemoteConfigManager(), AndroidPreferences(this)), config)
    }
}

class AndroidAdManager : AdManager {
    // Implement Ads logic using AdMob
    override fun showBanner() {
        // Log or implement showing banner
    }
    override fun hideBanner() {
        // Log or implement hiding banner
    }
    override fun loadInterstitial() {
        // Log or implement loading interstitial
    }
    override fun showInterstitial() {
        // Log or implement showing interstitial
    }
}

class AndroidRemoteConfigManager : RemoteConfigManager {
    private val remoteConfig = FirebaseRemoteConfig.getInstance()
    
    init {
        val configSettings = FirebaseRemoteConfigSettings.Builder()
            .setMinimumFetchIntervalInSeconds(3600)
            .build()
        remoteConfig.setConfigSettingsAsync(configSettings)
        try {
            remoteConfig.setDefaultsAsync(R.xml.remote_config_defaults)
        } catch (e: Exception) {
            // Handle or log error if R class not found during compilation if setup is incomplete
        }
    }

    override fun fetchAndActivate(onComplete: (Boolean) -> Unit) {
        remoteConfig.fetchAndActivate().addOnCompleteListener { task ->
            onComplete(task.isSuccessful)
        }
    }
    
    override fun getString(key: String): String = remoteConfig.getString(key)
    override fun getBoolean(key: String): Boolean = remoteConfig.getBoolean(key)
    override fun getLong(key: String): Long = remoteConfig.getLong(key)
    override fun getDouble(key: String): Double = remoteConfig.getDouble(key)
}

class AndroidPreferences(context: android.content.Context) : GamePreferences {
    private val masterKey = MasterKey.Builder(context)
        .setKeyScheme(MasterKey.KeyScheme.AES256_GCM)
        .build()

    private val sharedPreferences = EncryptedSharedPreferences.create(
        context,
        "secret_shared_prefs",
        masterKey,
        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM
    )

    override fun saveString(key: String, value: String) { sharedPreferences.edit().putString(key, value).apply() }
    override fun getString(key: String, defaultValue: String): String = sharedPreferences.getString(key, defaultValue) ?: defaultValue
    override fun saveBoolean(key: String, value: Boolean) { sharedPreferences.edit().putBoolean(key, value).apply() }
    override fun getBoolean(key: String, defaultValue: Boolean): Boolean = sharedPreferences.getBoolean(key, defaultValue)
    override fun saveInt(key: String, value: Int) { sharedPreferences.edit().putInt(key, value).apply() }
    override fun getInt(key: String, defaultValue: Int): Int = sharedPreferences.getInt(key, defaultValue)
}
