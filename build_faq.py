"""Builds faq_shopnova.jsonl, return_rules.json and faq_eval.jsonl for the ShopNova agent."""
import json

F = []
def q(id_, category, intents, question, answer, escalate=False):
    F.append({"id": id_, "category": category, "intents": intents,
              "question": question, "answer": answer, "escalate": escalate})

# ---------------- ORDER ----------------
q("FAQ-ORD-01", "ORDER", ["place_order"], "How do I place an order?",
  "Add the items to your cart, click Checkout, choose a delivery option and a payment method, then confirm. "
  "You receive an order confirmation email with your order number (format SN-123456) within a few minutes.")
q("FAQ-ORD-02", "ORDER", ["place_order"], "Can I order without creating an account?",
  "Yes, guest checkout is available. You will need an email address to receive the confirmation and tracking. "
  "Guest orders cannot be viewed in an account later, so keep your order number.")
q("FAQ-ORD-03", "ORDER", ["cancel_order"], "How can I cancel my order?",
  "You can cancel an order free of charge as long as its status is 'Processing' (not yet shipped): go to My account > Orders > Cancel order. "
  "Once the order is shipped it can no longer be cancelled; you can refuse the delivery or return the items under our returns policy.")
q("FAQ-ORD-04", "ORDER", ["cancel_order"], "Can I cancel a personalised item?",
  "Personalised items (engraving, custom print) can only be cancelled within 2 hours of ordering, before production starts. "
  "After that they can be neither cancelled nor returned, unless they arrive defective.")
q("FAQ-ORD-05", "ORDER", ["change_order"], "Can I modify my order after placing it?",
  "While the order status is 'Processing' you can change quantities or remove items from My account > Orders > Modify. "
  "You cannot add new items to an existing order; place a second order instead. Once shipped, an order cannot be modified.")
q("FAQ-ORD-06", "ORDER", ["track_order"], "How do I track my order?",
  "When your order ships you receive an email with the carrier and tracking number. You can also follow it in My account > Orders > Track. "
  "Tracking can take up to 24 hours to show the first scan after the shipping email.")
q("FAQ-ORD-07", "ORDER", ["track_order"], "What do the order statuses mean?",
  "Processing: payment received, order being prepared. Shipped: handed to the carrier. In transit: on its way. "
  "Out for delivery: arriving today. Delivered: delivered or left at the relay point. Cancelled: the order was cancelled and any payment is refunded.")
q("FAQ-ORD-08", "ORDER", ["track_order", "delivery_period"], "My tracking has not updated for several days. What should I do?",
  "Carriers sometimes skip scans, so wait until the latest estimated delivery date. If there is still no update 7 business days after shipping "
  "(10 for international orders), the parcel may be lost: we open an investigation with the carrier and a customer advisor contacts you.",
  escalate=True)

# ---------------- DELIVERY ----------------
q("FAQ-DEL-01", "DELIVERY", ["delivery_options"], "What delivery options do you offer?",
  "Standard home delivery (3-5 business days, EUR 4.90, free from EUR 49), Express home delivery (1-2 business days, EUR 9.90) "
  "and Relay point delivery (3-6 business days, EUR 3.90). Prices apply to mainland France.")
q("FAQ-DEL-02", "DELIVERY", ["delivery_options"], "Do you deliver outside France?",
  "Yes, we deliver to all EU countries, Switzerland and the United Kingdom with Standard delivery only. "
  "International delivery costs EUR 12.90 and takes 5-10 business days. Customs fees for Switzerland and the UK are paid by the customer.")
q("FAQ-DEL-03", "DELIVERY", ["delivery_period"], "When will my order arrive?",
  "Orders placed before 2 p.m. on a business day ship the same day; later orders ship the next business day. "
  "Add the delivery time of the option you chose: 3-5 business days for Standard, 1-2 for Express, 3-6 for Relay point.")
q("FAQ-DEL-04", "DELIVERY", ["delivery_period"], "My order is late. Is that normal?",
  "Delays of 1-2 days can happen during sales periods and holidays. If your parcel is more than 3 business days past the estimated date, "
  "contact us with your order number and we will check with the carrier.")
q("FAQ-DEL-05", "DELIVERY", ["track_order", "complaint"], "The tracking says delivered but I did not receive my parcel.",
  "Check with neighbours, your building reception and your mailbox, and wait 24 hours: carriers sometimes mark parcels delivered early. "
  "If it is still missing, contact us within 7 days: this is handled as a lost parcel by a customer advisor, who opens a claim with the carrier.",
  escalate=True)
q("FAQ-DEL-06", "DELIVERY", ["complaint", "get_refund"], "My item arrived damaged or broken. What should I do?",
  "Report it within 7 days of delivery from My account > Orders > Report a problem, with photos of the item and of the packaging. "
  "A customer advisor reviews every damaged-item report and offers a replacement or a refund; you never pay the return shipping.",
  escalate=True)
q("FAQ-DEL-07", "DELIVERY", ["complaint"], "I received the wrong item or an item is missing.",
  "Report it within 7 days from My account > Orders > Report a problem with a photo of what you received. "
  "We send the missing or correct item at no cost and provide a prepaid label to return the wrong one.")

# ---------------- SHIPPING ADDRESS ----------------
q("FAQ-ADR-01", "SHIPPING_ADDRESS", ["change_shipping_address"], "How do I change the delivery address of my order?",
  "While the order status is 'Processing', change the address in My account > Orders > Modify. "
  "Once the order has shipped, we cannot change the address; you can try to redirect the parcel from the carrier's tracking page, but this is not guaranteed.")
q("FAQ-ADR-02", "SHIPPING_ADDRESS", ["set_up_shipping_address"], "How do I add or save a shipping address?",
  "Go to My account > Addresses > Add an address. You can save several addresses and choose a default one; "
  "the default address is pre-selected at checkout.")
q("FAQ-ADR-03", "SHIPPING_ADDRESS", ["set_up_shipping_address"], "Why is my address rejected at checkout?",
  "Check that the postcode matches the city and that the country is one we deliver to. P.O. boxes are not accepted for home delivery; "
  "choose a relay point instead.")

# ---------------- CANCELLATION FEE ----------------
q("FAQ-FEE-01", "CANCELLATION_FEE", ["check_cancellation_fee"], "Is there a fee to cancel an order?",
  "No. Cancelling an order that has not shipped is free and you are refunded in full. "
  "The only charge related to returns is the EUR 4.90 return label for change-of-mind returns.")
q("FAQ-FEE-02", "CANCELLATION_FEE", ["check_cancellation_fee"], "Is there a fee to cancel my ShopNova Plus membership?",
  "No. ShopNova Plus (EUR 29 per year, free Express delivery) can be cancelled at any time from My account > Membership with no fee. "
  "If you cancel within 14 days of subscribing and have not used the benefit, you are refunded in full.")

# ---------------- REFUND ----------------
q("FAQ-REF-01", "REFUND", ["check_refund_policy"], "What is your returns policy?",
  "You can return most items within 30 days of delivery, unused and in their original packaging. "
  "Start the return from My account > Orders > Return an item to get a return label. Some items cannot be returned (see the list of non-returnable items).")
q("FAQ-REF-02", "REFUND", ["check_refund_policy"], "Which items cannot be returned?",
  "Personalised items, opened hygiene and beauty products, underwear and swimwear without their hygiene seal, gift cards and digital products cannot be returned, "
  "unless they arrive defective.")
q("FAQ-REF-03", "REFUND", ["check_refund_policy", "get_refund"], "How much will I be refunded?",
  "You are refunded the price paid for the returned items. If you return the whole order within 14 days of delivery, the standard delivery cost is also refunded. "
  "For change-of-mind returns, the EUR 4.90 return label is deducted; it is free if the item is defective, damaged or wrong.")
q("FAQ-REF-04", "REFUND", ["get_refund"], "How do I get a refund?",
  "Request a return from My account > Orders > Return an item, print the label and drop the parcel at a relay point. "
  "Every refund is checked by a customer advisor before it is issued. Refunds above EUR 50 are always reviewed individually.")
q("FAQ-REF-05", "REFUND", ["track_refund"], "When will I receive my refund?",
  "The refund is issued within 5 business days after our warehouse receives your return, to the original payment method. "
  "Your bank may need 3-5 more business days to show it. Gift card payments are refunded to a new gift card.")
q("FAQ-REF-06", "REFUND", ["track_refund"], "How can I check the status of my refund?",
  "Go to My account > Orders > Returns. Statuses are: Return requested, Parcel received, Refund approved, Refund issued. "
  "You also receive an email when the refund is issued.")
q("FAQ-REF-07", "REFUND", ["get_refund", "check_refund_policy"], "My return period has expired. Can I still get a refund?",
  "Returns are accepted up to 30 days after delivery. After that we cannot accept a change-of-mind return. "
  "If the item is faulty, it is covered by the 2-year legal guarantee of conformity: contact us with a description and photos.")

# ---------------- PAYMENT ----------------
q("FAQ-PAY-01", "PAYMENT", ["check_payment_methods"], "Which payment methods do you accept?",
  "We accept Visa, Mastercard, Carte Bancaire, American Express, PayPal, Apple Pay, Google Pay and ShopNova gift cards. "
  "We do not accept cheques or cash on delivery.")
q("FAQ-PAY-02", "PAYMENT", ["check_payment_methods"], "Can I pay in several instalments?",
  "Yes, orders over EUR 100 paid by card can be split into 3 instalments with no fees. Choose 'Pay in 3' at checkout; "
  "the first instalment is charged at the order and the others 30 and 60 days later.")
q("FAQ-PAY-03", "PAYMENT", ["payment_issue"], "My payment was declined. Why?",
  "Common causes are insufficient funds, an expired card, a card spending limit, or a failed 3-D Secure confirmation in your banking app. "
  "Check these points and try again, or use another payment method. ShopNova never sees the reason given by your bank.")
q("FAQ-PAY-04", "PAYMENT", ["payment_issue"], "I was charged twice for the same order.",
  "Often one of the two lines is a temporary pre-authorisation that your bank releases within 3-7 business days. "
  "If both charges are still there after 7 days, contact us with your order number and a bank statement and an advisor will refund the duplicate.")
q("FAQ-PAY-05", "PAYMENT", ["payment_issue"], "My payment went through but I have no order confirmation.",
  "Check your spam folder and My account > Orders. If the order is not there after 1 hour, the payment was not completed "
  "and any amount reserved on your card is released automatically within 7 days.")

# ---------------- INVOICE ----------------
q("FAQ-INV-01", "INVOICE", ["get_invoice"], "How do I get the invoice for my order?",
  "Invoices are available once the order has shipped, in My account > Orders > Download invoice (PDF). "
  "Guest customers can request it by replying to the order confirmation email.")
q("FAQ-INV-02", "INVOICE", ["get_invoice"], "Can I get an invoice with my company name and VAT number?",
  "Yes. Enter the company name and intra-EU VAT number in the billing address at checkout. "
  "An invoice cannot be re-issued under another name after it has been generated.")
q("FAQ-INV-03", "INVOICE", ["check_invoice"], "There is a mistake on my invoice. What can I do?",
  "Contact us with the order number and the error (amount, address, name). If the amount is wrong, "
  "an advisor checks the order and issues a corrected invoice or a credit note.")

# ---------------- ACCOUNT ----------------
q("FAQ-ACC-01", "ACCOUNT", ["create_account"], "How do I create an account?",
  "Click Sign in > Create an account, enter your email and a password of at least 8 characters, then click the link in the confirmation email. "
  "The link is valid for 24 hours.")
q("FAQ-ACC-02", "ACCOUNT", ["registration_problems"], "I cannot create an account. What is wrong?",
  "If the email is already used, an account exists: use 'Forgot password'. If you did not receive the confirmation email, "
  "check your spam folder and request a new one from the sign-in page. Disposable email addresses are not accepted.")
q("FAQ-ACC-03", "ACCOUNT", ["recover_password"], "I forgot my password.",
  "Click Sign in > Forgot password and enter your email. You receive a reset link valid for 1 hour. "
  "For security, customer service can never see or send you your password.")
q("FAQ-ACC-04", "ACCOUNT", ["edit_account"], "How do I change my email, name or phone number?",
  "Go to My account > Personal details. Changing your email requires your current password and a confirmation sent to the new address.")
q("FAQ-ACC-05", "ACCOUNT", ["delete_account"], "How do I delete my account?",
  "Go to My account > Privacy > Delete my account. Deletion is final after 30 days; during that time you can cancel it by signing in. "
  "Orders still in progress must be delivered first, and invoices are kept for 10 years as required by law.")
q("FAQ-ACC-06", "ACCOUNT", ["switch_account"], "How do I switch to another account or merge two accounts?",
  "Sign out from My account > Sign out, then sign in with the other email. Accounts cannot be merged, "
  "but you can move saved addresses manually; order history stays with the original account.")

# ---------------- NEWSLETTER ----------------
q("FAQ-NEW-01", "NEWSLETTER", ["newsletter_subscription"], "How do I subscribe to the newsletter?",
  "Tick the newsletter box in My account > Communication preferences or enter your email at the bottom of any page. "
  "New subscribers receive a 10% welcome code valid on a first order over EUR 30.")
q("FAQ-NEW-02", "NEWSLETTER", ["newsletter_subscription"], "How do I unsubscribe from the newsletter?",
  "Click 'Unsubscribe' at the bottom of any newsletter or untick the box in My account > Communication preferences. "
  "It takes effect within 48 hours. You will still receive emails about your orders.")

# ---------------- FEEDBACK / CONTACT ----------------
q("FAQ-FBK-01", "FEEDBACK", ["review"], "How can I leave a review?",
  "7 days after delivery we email you a link to review each item. You can also review from My account > Orders. "
  "Reviews are checked before publication and must not contain personal data or offensive language.")
q("FAQ-FBK-02", "FEEDBACK", ["complaint"], "How do I make a complaint?",
  "Use the contact form and choose 'Complaint', with your order number if it concerns an order. "
  "We acknowledge it within 24 hours and a customer advisor replies within 2 business days.", escalate=True)
q("FAQ-CON-01", "CONTACT", ["contact_customer_service"], "How can I contact customer service?",
  "By chat and contact form 24/7 on the website, by email at support@shopnova.example, and by phone at +33 1 23 45 67 89 "
  "from Monday to Friday, 9 a.m. to 6 p.m. (Paris time).")
q("FAQ-CON-02", "CONTACT", ["contact_human_agent"], "I want to talk to a human agent.",
  "Type 'agent' in the chat or call +33 1 23 45 67 89 (Monday-Friday, 9 a.m.-6 p.m.). "
  "Your request and its history are passed to a customer advisor so you do not have to repeat yourself.", escalate=True)

with open("faq_shopnova.jsonl", "w", encoding="utf-8") as f:
    for e in F:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")

# ---------------- Business rules (used by compute_refund and the 'Règles métier' gateway) ----------------
rules = {
    "currency": "EUR",
    "return_window_days": 30,
    "full_shipping_refund_window_days": 14,
    "change_of_mind_return_label_fee": 4.90,
    "damage_or_wrong_item_report_window_days": 7,
    "lost_parcel_no_update_business_days": {"domestic": 7, "international": 10},
    "refund_processing_business_days": 5,
    "non_returnable_categories": ["personalised", "hygiene_opened", "underwear_swimwear_unsealed",
                                  "gift_card", "digital"],
    "free_return_reasons": ["defective", "damaged", "wrong_item"],
    "escalation": {
        "lost_parcel": True,
        "damaged_item": True,
        "refund_amount_above": 50.0,
        "complaint": True,
        "contact_human_agent": True
    },
    "human_approval_required_for": ["any_refund", "any_refusal", "verification_failed"],
    "source_faq_ids": ["FAQ-REF-01", "FAQ-REF-02", "FAQ-REF-03", "FAQ-REF-04", "FAQ-DEL-05", "FAQ-DEL-06", "FAQ-ORD-08"]
}
with open("return_rules.json", "w", encoding="utf-8") as f:
    json.dump(rules, f, indent=2, ensure_ascii=False)

# ---------------- Retrieval eval set: customer phrasing (typos, colloquial), expected FAQ ids ----------------
E = [
    ("hey where is my package?? ordered last week", ["FAQ-ORD-06", "FAQ-DEL-03"]),
    ("i want to cancel order SN-482913 i changed my mind", ["FAQ-ORD-03"]),
    ("can u tell me what 'in transit' means on my order", ["FAQ-ORD-07"]),
    ("tracking hasnt moved in 9 days, is my parcel lost?", ["FAQ-ORD-08"]),
    ("it says delivered but nothing at my door", ["FAQ-DEL-05"]),
    ("the vase came completely smashed", ["FAQ-DEL-06"]),
    ("how much is express shipping", ["FAQ-DEL-01"]),
    ("do you ship to switzerland", ["FAQ-DEL-02"]),
    ("I need to change the address, I moved", ["FAQ-ADR-01"]),
    ("is there a charge if i cancel", ["FAQ-FEE-01"]),
    ("how many days do I have to send something back", ["FAQ-REF-01"]),
    ("can i return a swimsuit i tried on", ["FAQ-REF-02"]),
    ("will you refund the shipping cost too?", ["FAQ-REF-03"]),
    ("sent my return 2 weeks ago, still no money", ["FAQ-REF-05", "FAQ-REF-06"]),
    ("do you take paypal", ["FAQ-PAY-01"]),
    ("you charged my card two times!!", ["FAQ-PAY-04"]),
    ("where can i download my invoice", ["FAQ-INV-01"]),
    ("i need the bill with my company VAT number", ["FAQ-INV-02"]),
    ("forgot my pasword cant log in", ["FAQ-ACC-03"]),
    ("please delete all my data and my account", ["FAQ-ACC-05"]),
    ("stop sending me those marketing emails", ["FAQ-NEW-02"]),
    ("let me speak to a real person", ["FAQ-CON-02"]),
    ("what are your phone hours", ["FAQ-CON-01"]),
    ("my card keeps getting declined at checkout", ["FAQ-PAY-03"]),
    ("can I add another item to the order I placed this morning", ["FAQ-ORD-05"]),
    # out of scope: retrieval should not find a confident answer -> escalate / ask
    ("do you sell electric scooters", []),
    ("what is your company's carbon footprint policy", []),
]
with open("faq_eval.jsonl", "w", encoding="utf-8") as f:
    for i, (query, ids) in enumerate(E, 1):
        f.write(json.dumps({"qid": f"Q{i:02d}", "query": query, "expected_faq_ids": ids}, ensure_ascii=False) + "\n")

print(len(F), "FAQ entries,", len(E), "eval queries")
