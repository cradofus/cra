package com.mygdx.game.screens

import com.badlogic.gdx.Gdx
import com.badlogic.gdx.graphics.GL20
import com.mygdx.game.MyGame

class LoadingScreen(game: MyGame) : BaseScreen(game) {
    private var progress = 0f

    override fun render(delta: Float) {
        progress += delta
        Gdx.gl.glClearColor(0.1f, 0.1f, 0.1f, 1f)
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT)

        if (progress > 2f) { // Fake loading time
            game.screen = MainMenuScreen(game)
        }
    }
}
