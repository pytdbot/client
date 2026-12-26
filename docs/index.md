---
template: home.html
description: Pytdbot puts TDLib, Telegram's own client library, behind typed async Python. Write a bot or automate your own account with the same code.
hide: [navigation, toc]
---

<section class="hero" markdown="0">
  <div class="hero-text">
    <svg class="saudi" viewBox="0 0 338 113" role="img" aria-label="Saudi Made"><use href="assets/saudi-made.svg#logo"/></svg>
    <h1>All of Telegram, in&nbsp;async Python.</h1>
    <p>Pytdbot puts TDLib, Telegram's own client library, behind typed async Python. Write a bot or automate your own account with the same code.</p>
    <!-- home:install -->
    <p class="actions"><a class="button" href="getting-started/quickstart/">Write your first bot</a> <a class="button quiet" href="reference/">API reference</a></p>
  </div>
  <svg class="bot" viewBox="0 0 136 172" aria-hidden="true"><path d="M0 68a68 68 0 1 1 68 68c-22 0-33 9-34 30v6H0Z"/><g class="look"><g class="eyes"><rect x="44.5" y="49" width="15" height="34" rx="7.5"/><rect x="84.5" y="49" width="15" height="34" rx="7.5"/></g></g></svg>
</section>

<!-- home:stage -->

<section class="band send-band" markdown="0">
  <div class="words">
    <h2>Send files {{ file_times }}&nbsp;times larger</h2>
    <p>On Telegram's hosted Bot API, a bot can send files of up to {{ bot_api_send }}&nbsp;MB and download up to {{ bot_api_download }}&nbsp;MB.</p>
    <p>Pytdbot connects to Telegram itself, so your bot sends and downloads up to {{ file_limit }}&nbsp;MB. There is no webhook to host and no polling.</p>
    <p><a href="guides/bot-api/">What else is different from the Bot API</a></p>
  </div>
  <!-- home:send -->
</section>

<section class="band api-band" markdown="0">
  <!-- home:api -->
  <div class="words">
    <h2>Every method Telegram has, typed</h2>
    <!-- home:counts -->
    <p>The methods are generated from TDLib's own schema, so your editor knows every parameter and the documentation of each one.</p>
    <p><a href="guides/tdlib-methods/">Call any TDLib method</a></p>
  </div>
</section>

<section class="board" markdown="0">
  <!-- home:board -->
</section>
