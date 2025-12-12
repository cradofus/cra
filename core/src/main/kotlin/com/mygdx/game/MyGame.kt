package com.mygdx.game

import com.badlogic.gdx.Game
import com.badlogic.gdx.graphics.g2d.SpriteBatch
import com.mygdx.game.screens.LoadingScreen
import com.mygdx.game.utils.AdManager
import com.mygdx.game.utils.GamePreferences
import com.mygdx.game.utils.RemoteConfigManager

class MyGame(
    val adManager: AdManager,
    val remoteConfigManager: RemoteConfigManager,
    val gamePreferences: GamePreferences
) : Game() {
    lateinit var batch: SpriteBatch

    override fun create() {
        batch = SpriteBatch()
        // Initialize remote config
        remoteConfigManager.fetchAndActivate { success ->
            println("Remote Config fetched: $success")
        }
        setScreen(LoadingScreen(this))
    }

    override fun dispose() {
        batch.dispose()
        super.dispose()
    }
}
