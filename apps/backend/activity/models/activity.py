"""
NOT EXECUTED IN THIS SANDBOX — see users/models/user.py for why.

Immutable audit log per the boss's doc §11 ("You want an immutable
historical record") — there's deliberately no updated_at, and nothing
in this whole app ever calls .save() on an existing row or .delete().

`actor` is nullable + SET_NULL: an activity record should survive the
user who caused it being deleted later.

`actor_name` stores a snapshot of the actor's name at the time of the
activity. This ensures the actor remains identifiable even after the
associated user account is deleted.

`changes` is a free-form JSON before/after diff, since every module's
fields differ.
"""

from django.db import models


class Activity(models.Model):
    actor = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activity_records",
    )
    actor_name = models.CharField(max_length=255, null=True, blank=True)
    action = models.CharField(max_length=30)
    module = models.CharField(max_length=30)
    message = models.CharField(max_length=500)
    entity_id = models.IntegerField(null=True, blank=True)
    changes = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "activity"
        ordering = ["-created_at"]

    def __str__(self):
        return self.message