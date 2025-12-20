from locust import HttpUser, task, between

class FastAPIUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        # Disable SSL certificate verification for all requests
        self.client.verify = False

    @task(3)
    def list_users(self):
        """Fetch all users"""
        self.client.get("/api/v1/users/")

    @task(2)
    def list_bookings(self):
        """Fetch all bookings"""
        self.client.get("/api/v1/bookings/")

    @task(1)
    def list_tours(self):
        """Fetch all tours"""
        self.client.get("/api/v1/tours/")
