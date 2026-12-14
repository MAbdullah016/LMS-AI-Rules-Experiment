from activity.activity_manager.activity_constants import (
    ACTION_VALIDATION_FAILED,
    ACTION_NAMES,
    HTTP_METHOD_ACTIONS,
    MODULE_BY_CODE,
    MODULE_MAPPING,
)

from activity.domain.application.interfaces.activity_data import ActivityDataInterface
from activity.domain.application.usecases.create_activity import CreateActivityUseCase
from activity.domain.application.usecases.delete_activity import DeleteActivityUseCase
from activity.domain.application.usecases.update_activity import UpdateActivityUseCase
from repo_configuration.config import ConfigurationRepository


class ActivityHelper:

    def __init__(self):
        activity_repository = ConfigurationRepository.activity_repository()

        self.activity_use_cases = {
            "POST": CreateActivityUseCase(activity_repository),
            "PUT": UpdateActivityUseCase(activity_repository),
            "DELETE": DeleteActivityUseCase(activity_repository),
        }

    def record_activity(self, request, result, old_data=None, new_data=None, module=None):
        use_case = self.activity_use_cases.get(request.method)

        if not use_case:
            return

        module = self.get_module(request)

        if not module:
            return

        action = HTTP_METHOD_ACTIONS.get(
            (request.method, request.resolver_match.url_name),
            HTTP_METHOD_ACTIONS.get(request.method),
        )

        actor = request.user if request.user.is_authenticated else result
        actor_name = actor.name if actor else "Anonymous"

        activity_data = self.create_activity_data(
            action=action,
            module=module,
            actor_id=actor.id if actor else None,
            actor_name=actor_name,
            message=self.get_message(
                request=request,
                method=request.method,
                module=module,
                result=result,
                actor_name=actor_name,
            ),
        )

        if request.method == "POST":
            use_case.create_activity(activity_data)

        elif request.method == "PUT":
            activity_data.changes = self.get_changes(old_data, new_data, module)
            use_case.update_activity(activity_data)

        elif request.method == "DELETE":
            use_case.delete_activity(activity_data)

    def record_validation_failure(self, request, error):
        module = self.get_module(request)
        
        action = HTTP_METHOD_ACTIONS.get(
            (request.method, request.resolver_match.url_name),
            HTTP_METHOD_ACTIONS.get(request.method),
        )

        if not module or not action:
            return

        attempted_action = ACTION_NAMES[action][1]

        actor = request.user if request.user.is_authenticated else None

        message = self.get_message(
            request=request,
            method=None,
            module=module,
            actor_name=actor.name if actor else "Anonymous",
            attempted_action=attempted_action,
            error=error,
        )

        activity_data = self.create_activity_data(
            action=ACTION_VALIDATION_FAILED,
            module=module,
            actor_id=actor.id if actor else None,
            actor_name=actor.name if actor else "Anonymous",
            message=message,
        )

        self.activity_use_cases["POST"].create_activity(activity_data)

    def create_activity_data(
        self, action, module, actor_id, actor_name, message, changes=None
    ):
        return ActivityDataInterface(
            action=action,
            module=module,
            actor_id=actor_id,
            actor_name=actor_name,
            message=message,
            changes=changes,
        )

    def get_module(self, request):
        url_name = request.resolver_match.url_name

        if not url_name:
            return None

        module_key = url_name.split("-")[0]

        module_data = MODULE_MAPPING.get(module_key)

        return module_data[0] if module_data else None

    def get_message(
        self,
        request,
        method,
        module,
        result=None,
        actor_name=None,
        attempted_action=None,
        error=None,
    ):
        module_data = MODULE_BY_CODE.get(module)

        if not module_data:
            return None

        module_name = module_data[1]
        article = module_data[2]

        if error is not None:
            return (
                f"{actor_name} tried to "
                f"{attempted_action} {article} {module_name} "
                f"but failed because {error}."
            )

        name = (result.label if module == "USER_ROLE" else result.name ) if result else ""

        action = HTTP_METHOD_ACTIONS.get((method, request.resolver_match.url_name), HTTP_METHOD_ACTIONS.get(method))

        if not action:
            return None

        verb = ACTION_NAMES[action][0]

        if module == "USER_AUTHENTICATION":
            return f"{actor_name} has {verb}."

        return (
            f"{actor_name} has {verb} "
            f"{article} {module_name}"
            + (f" {name}." if name else ".")
        )

    def get_changes(self, old_data, new_data, module):
        if old_data is None or new_data is None:
            return None

        changes = {}

        if module == "USER_ROLE":
            if old_data.code != new_data.code:
                changes["code"] = {
                    "old": old_data.code,
                    "new": new_data.code,
                }

            if old_data.label != new_data.label:
                changes["label"] = {
                    "old": old_data.label,
                    "new": new_data.label,
                }

        else:
            if old_data.name != new_data.name:
                changes["name"] = {
                    "old": old_data.name,
                    "new": new_data.name,
                }

            if old_data.email != new_data.email:
                changes["email"] = {
                    "old": old_data.email,
                    "new": new_data.email,
                }

            if old_data.role_id != new_data.role_id:
                changes["role_id"] = {
                    "old": old_data.role_id,
                    "new": new_data.role_id,
                }

            if old_data.is_active != new_data.is_active:
                changes["is_active"] = {
                    "old": old_data.is_active,
                    "new": new_data.is_active,
                }

        return changes or None