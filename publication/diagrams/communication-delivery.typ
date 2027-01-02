#import "style.typ": *

#figure("What did the provider report?",
  "The attempt used an email endpoint. A delivery event records the provider’s reported status for that attempt.", {
  columns(
    ("Delivery attempt", "April issue"),
    ("Delivery event", "Provider report"),
    ("Email endpoint", "alex@example.org"),
    ("Delivery status", "Delivered"),
    "attemptEndpoint",
    "deliveryStatus",
    top-link: "hasDeliveryEvent",
  )
})
