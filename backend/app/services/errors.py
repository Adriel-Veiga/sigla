class DuplicateSapNumberError(Exception):
    pass


class ContractNotFoundError(Exception):
    pass


class CycleAlreadyExistsError(Exception):
    def __init__(self, competence: str) -> None:
        super().__init__(f"Ciclo já existe para a competência {competence}.")
        self.competence = competence


class CycleStepNotFoundError(Exception):
    def __init__(self, key: str) -> None:
        super().__init__(f"Etapa {key} não encontrada no ciclo.")
        self.key = key


class CycleSubstepNotFoundError(Exception):
    def __init__(self, key: str) -> None:
        super().__init__(f"Subitem {key} não encontrado no ciclo.")
        self.key = key
