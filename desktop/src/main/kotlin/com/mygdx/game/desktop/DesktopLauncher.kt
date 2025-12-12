package com.mygdx.game.desktop

import com.badlogic.gdx.backends.lwjgl3.Lwjgl3Application
import com.badlogic.gdx.backends.lwjgl3.Lwjgl3ApplicationConfiguration
import com.mygdx.game.MyGame
import com.mygdx.game.utils.AdManager
import com.mygdx.game.utils.GamePreferences
import com.mygdx.game.utils.RemoteConfigManager

object DesktopLauncher {
    @JvmStatic
    fun main(args: Array<String>) {
        val config = Lwjgl3ApplicationConfiguration()
        config.setForegroundFPS(60)
        config.setTitle("My LibGDX Game")
        Lwjgl3Application(MyGame(DesktopAdManager(), DesktopRemoteConfigManager(), DesktopPreferences()), config)
    }
}

class DesktopAdManager : AdManager {
    override fun showBanner() { println("Desktop: showBanner") }
    override fun hideBanner() { println("Desktop: hideBanner") }
    override fun loadInterstitial() { println("Desktop: loadInterstitial") }
    override fun showInterstitial() { println("Desktop: showInterstitial") }
}

class DesktopRemoteConfigManager : RemoteConfigManager {
    override fun fetchAndActivate(onComplete: (Boolean) -> Unit) {
        println("Desktop: Remote Config fetched")
        onComplete(true)
    }
    override fun getString(key: String): String = ""
    override fun getBoolean(key: String): Boolean = false
    override fun getLong(key: String): Long = 0L
    override fun getDouble(key: String): Double = 0.0
}

class DesktopPreferences : GamePreferences {
    private val map = mutableMapOf<String, Any>()
    override fun saveString(key: String, value: String) { map[key] = value }
    override fun getString(key: String, defaultValue: String): String = map[key] as? String ?: defaultValue
    override fun saveBoolean(key: String, value: Boolean) { map[key] = value }
    override fun getBoolean(key: String, defaultValue: Boolean): Boolean = map[key] as? Boolean ?: defaultValue
    override fun saveInt(key: String, value: Int) { map[key] = value }
    override fun getInt(key: String, defaultValue: Int): Int = map[key] as? Int ?: defaultValue
}
