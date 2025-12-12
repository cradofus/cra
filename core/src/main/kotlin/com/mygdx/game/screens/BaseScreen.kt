package com.mygdx.game.screens

import com.badlogic.gdx.Screen
import com.mygdx.game.MyGame

abstract class BaseScreen(val game: MyGame) : Screen {
    override fun show() {}
    override fun render(delta: Float) {}
    override fun resize(width: Int, height: Int) {}
    override fun pause() {}
    override fun resume() {}
    override fun hide() {}
    override fun dispose() {}
}
