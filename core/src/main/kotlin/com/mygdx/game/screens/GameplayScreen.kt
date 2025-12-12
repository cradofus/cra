package com.mygdx.game.screens

import com.badlogic.gdx.Gdx
import com.badlogic.gdx.graphics.GL20
import com.badlogic.gdx.graphics.Pixmap
import com.badlogic.gdx.graphics.Texture
import com.mygdx.game.MyGame

class GameplayScreen(game: MyGame) : BaseScreen(game) {
    private lateinit var img: Texture
    private var x = 100f
    private var y = 100f

    override fun show() {
        // Create a texture programmatically
        val pixmap = Pixmap(64, 64, Pixmap.Format.RGBA8888)
        pixmap.setColor(0f, 1f, 0f, 1f)
        pixmap.fill()
        img = Texture(pixmap)
        pixmap.dispose()

        // Save something to prefs
        val count = game.gamePreferences.getInt("play_count", 0) + 1
        game.gamePreferences.saveInt("play_count", count)
        println("Play count: $count")
        
        // Maybe show interstitial
        if (count % 3 == 0) {
            game.adManager.showInterstitial()
        }
    }

    override fun render(delta: Float) {
        Gdx.gl.glClearColor(0f, 0f, 0.2f, 1f)
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT)

        game.batch.begin()
        game.batch.draw(img, x, y)
        game.batch.end()
        
        if (Gdx.input.isTouched) {
             x = Gdx.input.x.toFloat() - 32
             y = Gdx.graphics.height - Gdx.input.y.toFloat() - 32
        }
    }

    override fun dispose() {
        img.dispose()
    }
}
