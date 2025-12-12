package com.mygdx.game.screens

import com.badlogic.gdx.Gdx
import com.badlogic.gdx.graphics.GL20
import com.badlogic.gdx.graphics.g2d.BitmapFont
import com.mygdx.game.MyGame

class MainMenuScreen(game: MyGame) : BaseScreen(game) {
    private val font = BitmapFont()

    override fun show() {
        // Show banner ad when in main menu
        game.adManager.showBanner()
    }

    override fun hide() {
        game.adManager.hideBanner()
    }

    override fun render(delta: Float) {
        Gdx.gl.glClearColor(0.2f, 0.2f, 0.2f, 1f)
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT)

        game.batch.begin()
        font.draw(game.batch, "Main Menu: Tap to Start", 100f, 250f)
        game.batch.end()

        if (Gdx.input.justTouched()) {
            game.screen = GameplayScreen(game)
        }
    }

    override fun dispose() {
        font.dispose()
    }
}
