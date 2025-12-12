package com.mygdx.game.utils

interface RemoteConfigManager {
    fun fetchAndActivate(onComplete: (Boolean) -> Unit)
    fun getString(key: String): String
    fun getBoolean(key: String): Boolean
    fun getLong(key: String): Long
    fun getDouble(key: String): Double
}
