import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Jogo da Cobrinha",
    page_icon="🐍",
    layout="centered",
)

st.markdown(
    """
    <style>
        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1.5rem;
            max-width: 680px;
        }
        .game-header {
            text-align: center;
            margin-bottom: 0.5rem;
        }
        .game-header h1 {
            margin: 0;
            font-size: 2rem;
        }
        .game-header p {
            margin: 0.25rem 0 0 0;
            color: #6b7280;
            font-size: 0.95rem;
        }
    </style>
    <div class="game-header">
        <h1>🐍 Jogo da Cobrinha</h1>
        <p>Mova o mouse ou arraste/toque na tela para guiar a cobrinha</p>
    </div>
    """,
    unsafe_allow_html=True,
)

GAME_HTML = '''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<style>
  * {
    box-sizing: border-box;
    -webkit-tap-highlight-color: transparent;
  }
  body {
    margin: 0;
    padding: 8px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: transparent;
    color: #111827;
    display: flex;
    flex-direction: column;
    align-items: center;
    user-select: none;
  }
  .hud {
    width: 100%;
    max-width
