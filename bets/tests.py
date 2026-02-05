from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from bets import models, utils

User = get_user_model()


class BetsViewsTestCase(APITestCase):
    """Tests for bets views and business logic using DRF's APIClient.

    These are integration-style tests that exercise permissions, signals
    and view behavior as a client would (preferred by DRF docs).
    """

    @classmethod
    def setUpTestData(cls):
        # Create users used across tests
        cls.staff = User.objects.create_user(  # type: ignore
            username="staff",
            password="pass",
            is_staff=True,
            balance=Decimal("0.00"),
        )
        cls.manager = User.objects.create_user(  # type: ignore
            username="manager", password="pass", is_manager=True
        )
        cls.buyer = User.objects.create_user(  # type: ignore
            username="buyer", password="pass", balance=Decimal("10.00")
        )

    def setUp(self):
        # Create a fresh bet for each test. Signals will initialize prices.
        self.bet = models.Bet.objects.create(
            title="t",
            description="d",
            active=True,
            jackpot=Decimal("100.00"),
            base_share_price=Decimal("10.00"),
            created_by=self.staff,
        )

    def test_buy_shares_unauthenticated_returns_401(self):
        """Buying requires authentication (returns 401)."""
        url = f"/api/v1/bets/{self.bet.pk}/buy/"
        resp = self.client.post(
            url, {"side": "yes", "amount": 1}, format="multipart"
        )
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_buy_shares_insufficient_balance(self):
        """If user's balance < cost, view returns 409 and no share is created."""
        self.buyer.balance = Decimal("1.00")
        self.buyer.save()
        self.client.force_authenticate(user=self.buyer)
        url = f"/api/v1/bets/{self.bet.pk}/buy/"
        resp = self.client.post(
            url, {"side": "yes", "amount": 1}, format="multipart"
        )
        self.assertEqual(resp.status_code, status.HTTP_409_CONFLICT)
        self.assertFalse(resp.data.get("status"))
        self.assertFalse(
            models.Share.objects.filter(
                buyer=self.buyer, bet=self.bet
            ).exists()
        )

    def test_buy_shares_success_creates_share_and_updates_balance_and_bet(
        self,
    ):
        """Successful purchase creates a Share, debits balance and updates bet counts/prices."""
        self.client.force_authenticate(user=self.buyer)
        url = f"/api/v1/bets/{self.bet.pk}/buy/"
        # buy 1 YES share; yes_share_price is set by signals on Bet creation
        resp = self.client.post(
            url, {"side": "yes", "amount": 1}, format="multipart"
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data.get("status"))

        # refresh and assert buyer balance decreased by yes_share_price
        self.buyer.refresh_from_db()
        created_share = models.Share.objects.get(
            buyer=self.buyer, bet=self.bet
        )
        self.assertEqual(created_share.count, 1)
        self.assertEqual(created_share.side, "YES")
        self.assertEqual(
            created_share.bought_for, Decimal(str(self.bet.yes_share_price))
        )
        self.assertEqual(
            self.buyer.balance, Decimal("10.00") - created_share.bought_for
        )

        # signals should have incremented the bet counts
        self.bet.refresh_from_db()
        self.assertGreaterEqual(self.bet.yes_shares_sold, 1)
        self.assertIsNotNone(self.bet.yes_share_price)
        self.assertIsNotNone(self.bet.no_share_price)

    def test_buy_get_returns_prices(self):
        """GET on buy endpoint returns current yes/no prices and id."""
        self.client.force_authenticate(user=self.buyer)
        url = f"/api/v1/bets/{self.bet.pk}/buy/"
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data.get("id"), self.bet.pk)
        self.assertIn("yes_share_price", resp.data)
        self.assertIn("no_share_price", resp.data)

    def test_end_bet_get_returns_totals_and_jackpot(self):
        """Admin can GET totals for a bet (sums bought_for and returns jackpot)."""
        # create two shares
        models.Share.objects.create(
            buyer=self.buyer,
            bet=self.bet,
            side="YES",
            count=1,
            bought_for=Decimal("5.00"),
        )
        other = User.objects.create_user(  # type: ignore
            username="u2", password="pass", balance=Decimal("0.00")
        )
        models.Share.objects.create(
            buyer=other,
            bet=self.bet,
            side="NO",
            count=2,
            bought_for=Decimal("4.00"),
        )

        self.client.force_authenticate(user=self.staff)
        url = f"/api/v1/bets/{self.bet.pk}/end/"
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(
            Decimal(str(resp.data.get("total_money"))), Decimal("9.00")
        )
        self.assertEqual(
            Decimal(str(resp.data.get("jackpot"))), Decimal("100.00")
        )
        self.assertIn("There's a total of", resp.data.get("message", ""))

    def test_end_bet_post_pays_winners_and_deactivates_bet(self):
        """Posting ends a bet, pays winners based on count * base_share_price and deactivates bet."""
        # buyer has balance 0, share count 2, base_share_price 10 -> payout 20
        self.buyer.balance = Decimal("0.00")
        self.buyer.save()
        models.Share.objects.create(
            buyer=self.buyer,
            bet=self.bet,
            side="YES",
            count=2,
            bought_for=Decimal("10.00"),
        )

        self.client.force_authenticate(user=self.staff)
        url = f"/api/v1/bets/{self.bet.pk}/end/"
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data.get("status"))

        self.buyer.refresh_from_db()
        self.assertEqual(self.buyer.balance, Decimal("20.00"))

        self.bet.refresh_from_db()
        self.assertFalse(self.bet.active)

    def test_end_bet_forbidden_for_non_staff_or_manager(self):
        """Only staff or managers may end bets."""
        self.client.force_authenticate(user=self.buyer)
        url = f"/api/v1/bets/{self.bet.pk}/end/"
        resp = self.client.post(url)
        self.assertIn(
            resp.status_code,
            (status.HTTP_403_FORBIDDEN, status.HTTP_401_UNAUTHORIZED),
        )

    def test_end_bet_on_inactive_bet_returns_404(self):
        """If the bet is already inactive, views should return 404 (bet_is_valid)."""
        self.bet.active = False
        self.bet.save()
        self.client.force_authenticate(user=self.staff)
        url = f"/api/v1/bets/{self.bet.pk}/end/"
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_bet_creation_permissions(self):
        """Only managers or staff can create bets (IsManagerOrReadOnlyPermission)."""
        url = "/api/v1/bets/"
        data = {
            "title": "new",
            "description": "d",
            "jackpot": 100,
            "base_share_price": "1.00",
        }

        # regular user should be forbidden to create
        self.client.force_authenticate(user=self.buyer)
        resp = self.client.post(url, data, format="json")
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

        # manager can create
        self.client.force_authenticate(user=self.manager)
        resp = self.client.post(url, data, format="json")
        self.assertIn(
            resp.status_code, (status.HTTP_201_CREATED, status.HTTP_200_OK)
        )
        # created_by should be set to manager
        created = models.Bet.objects.get(title="new")
        self.assertEqual(created.created_by, self.manager)

    def test_calculate_price_properties(self):
        """Utility: yes+no prices should sum to base_share_price (within rounding)."""
        res = utils.calculate_price(
            yes_shares=10,
            no_shares=5,
            base_share_price=Decimal("1"),
            jackpot=100,
        )
        yes = Decimal(str(res["yes"]))
        no = Decimal(str(res["no"]))
        self.assertEqual(round(yes + no, 6), Decimal("1"))

    def test_signals_update_counts_and_prices_on_share_create_and_delete(self):
        """Creating and deleting shares should update Bet counters and recalc prices via signals."""
        initial_yes = self.bet.yes_shares_sold

        created_share = models.Share.objects.create(
            buyer=self.buyer,
            bet=self.bet,
            side="YES",
            count=3,
            bought_for=Decimal("3.00"),
        )
        self.bet.refresh_from_db()
        self.assertEqual(self.bet.yes_shares_sold, initial_yes + 3)
        self.assertIsNotNone(self.bet.yes_share_price)

        # deleting should decrement and update prices
        created_share.delete()
        self.bet.refresh_from_db()
        self.assertEqual(self.bet.yes_shares_sold, initial_yes)
