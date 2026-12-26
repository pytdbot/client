---
description: Send invoices in Telegram Stars, confirm the order, deliver it, refund it, and offer subscriptions.
---

# Payments

Bots sell digital goods and services in **Telegram Stars**, whose currency code is `XTR`. It needs no payment provider and no setup.

A payment has three steps: you send an invoice, you confirm the order, and Telegram tells you that it is paid.

## 1. Send an invoice

```python
@client.on_command("/buy")
async def buy(client: Client, message: types.Message):
    await message.reply_invoice(
        title="100 wallpapers",
        description="A pack of photos from old Jeddah.",
        amount=50,
        payload=b"wallpapers",
    )
```

`amount` is in Stars. `payload` is yours: the buyer does not see it, and it comes back in the next steps. The title can have 32 characters and the description 255.

To sell with a link instead, for example on a website or in a [Mini App](mini-apps.md):

```python
link = await client.createStarsInvoice(
    title="100 wallpapers", amount=50, payload=b"wallpapers", description="A pack."
)
if link:
    print(link.url)
```

## 2. Confirm the order

When the buyer presses Pay, Telegram asks whether you can deliver. You have ten seconds to answer, or the payment is cancelled.

```python
@client.on_updateNewPreCheckoutQuery()
async def confirm(client: Client, query: types.UpdateNewPreCheckoutQuery):
    error = "" if query.invoice_payload == b"wallpapers" else "This is no longer for sale."
    await client.answerPreCheckoutQuery(pre_checkout_query_id=query.id, error_message=error)
```

An empty `error_message` accepts the order.

## 3. Deliver

Deliver only when this message arrives. The order in step 2 is not paid yet.

```python
@client.on_message()
async def paid(client: Client, message: types.Message):
    if isinstance(message.content, types.MessagePaymentSuccessfulBot):
        payment = message.content
        print(
            message.from_id,
            payment.total_amount,
            payment.currency,
            payment.telegram_payment_charge_id,
        )
        await message.reply_text("Thank you! Here is your pack.")
```

Save `telegram_payment_charge_id` with the user id. You need both for a refund.

## Refund

```python
result = await client.refundStarPayment(
    user_id=user_id, telegram_payment_charge_id=charge_id
)
```

The chat then receives a message with [`MessagePaymentRefunded`][pytdbot.types.MessagePaymentRefunded]. It is the only message sent by the bot itself that reaches the handlers of a bot.

## Subscriptions

Pass `subscription_period` in seconds to charge again every period. Telegram accepts 30 days, which is `2592000`.

```python
link = await client.createStarsInvoice(
    title="Premium",
    description="All wallpapers, every month.",
    amount=100,
    payload=b"premium",
    subscription_period=30 * 86400,
)
```

Each payment arrives as step 3. `is_recurring` is true, `is_first_recurring` marks the first one, and `subscription_until_date` is when it ends. To cancel one:

```python
await client.editUserStarSubscription(
    user_id=user_id, telegram_payment_charge_id=charge_id, is_canceled=True
)
```

## Other currencies

For physical goods you can use a payment provider, which you connect in [@BotFather](https://t.me/BotFather). Build the invoice yourself. The amount is in the smallest unit, so `1500` with `"USD"` is 15 dollars.

```python
await client.sendMessageWithContent(
    chat_id,
    types.InputMessageInvoice(
        title="Rose water, 250 ml",
        description="Made from Taif roses.",
        payload=b"rose-water",
        provider_token="PROVIDER_TOKEN",
        invoice=types.Invoice(
            currency="USD",
            price_parts=[types.LabeledPricePart(label="Rose water", amount=1500)],
            need_shipping_address=True,
        ),
    ),
)
```

Next: [Mini Apps](mini-apps.md).
