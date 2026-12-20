from django.db import models


class Sale(models.Model):
    date = models.DateField()
    region = models.CharField(max_length=100)
    product = models.CharField(max_length=100)
    quantity = models.PositiveIntegerField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    uploaded_by = models.ForeignKey(
        "auth.User", on_delete=models.CASCADE, related_name="sales"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.date} | {self.region} | {self.amount} {self.currency}"
