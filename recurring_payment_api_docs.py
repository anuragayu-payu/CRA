#!/usr/bin/env python3

def show_recurring_payment_api_docs():
    print("=== PayU Recurring Payments API Documentation ===\n")
    
    print("🔗 BASE URL")
    print("Production: https://secure.payu.in/_payment")
    print("Sandbox: https://sandboxsecure.payu.in/_payment\n")
    
    print("🔑 AUTHENTICATION")
    print("Required Parameters:")
    print("• key: Merchant Key")
    print("• salt: Merchant Salt")
    print("• hash: SHA512 hash for security\n")
    
    print("📋 STEP 1: CREATE RECURRING PAYMENT")
    print("Endpoint: POST /_payment")
    print("Parameters:")
    print("• txnid: Unique transaction ID")
    print("• amount: Payment amount")
    print("• productinfo: Product description")
    print("• firstname: Customer first name")
    print("• email: Customer email")
    print("• phone: Customer phone")
    print("• surl: Success URL")
    print("• furl: Failure URL")
    print("• si: Subscription info (JSON)")
    print("• hash: Security hash\n")
    
    print("📝 SUBSCRIPTION INFO (si) PARAMETER")
    print("JSON Structure:")
    print('''{
  "billingCycle": "monthly",
  "paymentStartDate": "2024-01-15",
  "paymentEndDate": "2025-01-15",
  "billingAmount": "999.00",
  "billingCurrency": "INR",
  "billingInterval": 1,
  "remarks": "Monthly subscription"
}''')
    print()
    
    print("🔄 BILLING CYCLE OPTIONS")
    print("• daily: Daily recurring")
    print("• weekly: Weekly recurring") 
    print("• monthly: Monthly recurring")
    print("• yearly: Yearly recurring\n")
    
    print("🔐 HASH CALCULATION")
    print("Formula: SHA512(key|txnid|amount|productinfo|firstname|email|||||||||||salt)")
    print("Example in PHP:")
    print('''$hash = hash('sha512', 
    $key.'|'.$txnid.'|'.$amount.'|'.$productinfo.'|'.$firstname.'|'.$email.'|||||||||||'.$salt
);''')
    print()
    
    print("📤 SAMPLE REQUEST")
    print('''curl -X POST https://secure.payu.in/_payment \\
  -H "Content-Type: application/x-www-form-urlencoded" \\
  -d "key=YOUR_KEY" \\
  -d "txnid=TXN123456" \\
  -d "amount=999.00" \\
  -d "productinfo=Monthly Subscription" \\
  -d "firstname=John" \\
  -d "email=john@example.com" \\
  -d "phone=9876543210" \\
  -d "surl=https://yoursite.com/success" \\
  -d "furl=https://yoursite.com/failure" \\
  -d "si={\\"billingCycle\\":\\"monthly\\",\\"paymentStartDate\\":\\"2024-01-15\\"}" \\
  -d "hash=CALCULATED_HASH"''')
    print()
    
    print("📥 SUCCESS RESPONSE")
    print('''{
  "status": "success",
  "txnid": "TXN123456",
  "amount": "999.00",
  "productinfo": "Monthly Subscription",
  "firstname": "John",
  "email": "john@example.com",
  "mihpayid": "403993715529490434",
  "mode": "CC",
  "bank_ref_num": "1234567890",
  "bankcode": "CC",
  "cardnum": "XXXX1234",
  "si_status": "active",
  "si_id": "SI123456789"
}''')
    print()
    
    print("🔍 STEP 2: CHECK SUBSCRIPTION STATUS")
    print("Endpoint: POST /payment/op/getSubscriptionDetails")
    print("Parameters:")
    print("• key: Merchant Key")
    print("• command: getSubscriptionDetails")
    print("• var1: Subscription ID (si_id)")
    print("• hash: SHA512(key|command|var1|salt)\n")
    
    print("📊 SUBSCRIPTION STATUS RESPONSE")
    print('''{
  "status": 1,
  "msg": "Subscription Details",
  "subscription_details": {
    "si_id": "SI123456789",
    "status": "active",
    "billing_cycle": "monthly",
    "billing_amount": "999.00",
    "next_billing_date": "2024-02-15",
    "total_cycles": 12,
    "completed_cycles": 3,
    "customer_email": "john@example.com"
  }
}''')
    print()
    
    print("⏸️ STEP 3: PAUSE/CANCEL SUBSCRIPTION")
    print("Endpoint: POST /payment/op/cancelSubscription")
    print("Parameters:")
    print("• key: Merchant Key")
    print("• command: cancel_subscription")
    print("• var1: Subscription ID")
    print("• hash: SHA512(key|command|var1|salt)\n")
    
    print("🔔 WEBHOOKS")
    print("PayU sends notifications for:")
    print("• Successful recurring payments")
    print("• Failed payment attempts")
    print("• Subscription status changes")
    print("• Cancellation events\n")
    
    print("📋 WEBHOOK PAYLOAD")
    print('''{
  "mihpayid": "403993715529490434",
  "mode": "CC",
  "status": "success",
  "txnid": "TXN123456",
  "amount": "999.00",
  "productinfo": "Monthly Subscription",
  "firstname": "John",
  "email": "john@example.com",
  "si_id": "SI123456789",
  "si_status": "active",
  "billing_cycle": "monthly",
  "next_billing_date": "2024-02-15"
}''')
    print()
    
    print("🛠️ SDK INTEGRATION")
    print("Android:")
    print('''PayUPaymentParams.Builder builder = new PayUPaymentParams.Builder();
builder.setKey(key)
       .setTransactionId(txnId)
       .setAmount(amount)
       .setProductInfo(productInfo)
       .setFirstName(firstName)
       .setEmail(email)
       .setSurl(surl)
       .setFurl(furl)
       .setSubscriptionInfo(subscriptionInfo);''')
    print()
    
    print("iOS:")
    print('''let paymentParam = PUPaymentParam()
paymentParam.key = key
paymentParam.transactionID = txnId
paymentParam.amount = amount
paymentParam.productInfo = productInfo
paymentParam.firstName = firstName
paymentParam.email = email
paymentParam.subscriptionInfo = subscriptionInfo''')
    print()
    
    print("🧪 TEST CREDENTIALS")
    print("Sandbox Key: gtKFFx")
    print("Sandbox Salt: eCwWELxi")
    print("Test Card: 5123456789012346")
    print("CVV: 123")
    print("Expiry: 05/2026\n")
    
    print("❌ ERROR CODES")
    print("• E000: Success")
    print("• E001: Invalid parameters")
    print("• E002: Hash mismatch")
    print("• E003: Subscription not found")
    print("• E004: Payment failed")
    print("• E005: Insufficient funds\n")
    
    print("📞 SUPPORT")
    print("Technical Support: techsupport@payu.in")
    print("Documentation: https://docs.payu.in/")
    print("Developer Portal: https://developer.payu.in/")

if __name__ == "__main__":
    show_recurring_payment_api_docs()