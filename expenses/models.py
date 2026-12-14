from decimal import Decimal

from django.contrib.auth.models import User
from django.db import models
from django.utils.timezone import now


TWO_PLACES = Decimal(10) ** -2


class Currency(models.Model):
    symbol = models.CharField(max_length=10)
    name = models.CharField(max_length=200)

    class Meta:
        verbose_name_plural = "currencies"

    def __str__(self):
        return self.symbol + " -- " + self.name


class account_category:  # ruff:ignore[non-camel-case-class-name]
    # negative = payment
    funding_source = "fund"

    # positive = expense
    expenses = "exp"

    other = "other"


ACCOUNT_CATEGORY_CHOICES = (
    (account_category.funding_source, "Funding source"),
    (account_category.expenses, "Expenses"),
    (account_category.other, "Other"),
    )


class AccountGroup(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Account(models.Model):
    group = models.ForeignKey(AccountGroup, on_delete=models.CASCADE)
    symbol = models.CharField(max_length=20)
    name = models.CharField(max_length=200)
    currency = models.ForeignKey(Currency, on_delete=models.CASCADE)

    category = models.CharField(max_length=10,
            choices=ACCOUNT_CATEGORY_CHOICES)

    guardian = models.ForeignKey(
            User, null=True, blank=True, on_delete=models.CASCADE)

    class Meta:
        ordering = ["symbol"]

    def __str__(self):
        return self.symbol + " -- " + self.name

    def balance(self):
        result = Decimal(0)
        for ec in self.entry_components.all():
            result += ec.amount

        return result.quantize(TWO_PLACES)


class EntryCategory(models.Model):
    name = models.CharField(max_length=200)

    class Meta:
        verbose_name_plural = "entry categories"

    def __str__(self):
        return self.name


class Entry(models.Model):
    valid_date = models.DateField(default=now)

    description = models.CharField(max_length=200)

    create_date = models.DateTimeField(default=now)
    creator = models.ForeignKey(User, on_delete=models.CASCADE)

    category = models.ForeignKey(EntryCategory, on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = "entries"
        ordering = ["valid_date", "description"]

    def __str__(self):
        return "%s (%s)" % (
                self.description,
                self.valid_date)


class EntryComponent(models.Model):
    entry = models.ForeignKey(
            Entry, related_name="components", on_delete=models.CASCADE)
    account = models.ForeignKey(Account,
            related_name="entry_components", on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=19, decimal_places=2)

    class Meta:
        ordering = ["amount"]

    def __str__(self):
        return "Component %.2f on %s:%s" % (self.amount,
                self.account.symbol, self.account.name)


class EntryComment(models.Model):
    entry = models.ForeignKey(Entry, related_name="comments",
            on_delete=models.CASCADE)
    create_date = models.DateTimeField(default=now)
    creator = models.ForeignKey(User, on_delete=models.CASCADE)

    comment = models.TextField()

    def __str__(self):
        return "Comment on %s by %s" % (self.entry, self.creator)


class EntryValidation(models.Model):
    entry_component = models.ForeignKey(EntryComponent, on_delete=models.CASCADE)
    create_date = models.DateTimeField(default=now)
    validator = models.ForeignKey(User, on_delete=models.CASCADE)

    comments = models.TextField(null=True, blank=True)

    def __str__(self):
        return "Validation of %s by %s" % (
                self.entry_component, self.validator)
