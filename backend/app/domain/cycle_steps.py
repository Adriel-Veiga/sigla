from enum import StrEnum


class StepKey(StrEnum):
    RO = "RO"
    REPORT = "REPORT"
    MEASUREMENT = "MEASUREMENT"
    POST_MEASUREMENT = "POST_MEASUREMENT"


class StepStatus(StrEnum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


class SubstepKey(StrEnum):
    PEDIDO = "PEDIDO"
    FRS = "FRS"
    RM = "RM"
    NL = "NL"
    NL_APPROVAL = "NL_APPROVAL"
    PAYMENT_RELEASE = "PAYMENT_RELEASE"
    SUPPLIER_DOCUMENTS = "SUPPLIER_DOCUMENTS"


class SubstepStatus(StrEnum):
    PENDING = "PENDING"
    DONE = "DONE"


STEP_ORDER: tuple[StepKey, ...] = (
    StepKey.RO,
    StepKey.REPORT,
    StepKey.MEASUREMENT,
    StepKey.POST_MEASUREMENT,
)

STEP_LABELS: dict[StepKey, str] = {
    StepKey.RO: "RO",
    StepKey.REPORT: "Relatório consolidado",
    StepKey.MEASUREMENT: "Medição",
    StepKey.POST_MEASUREMENT: "Aprovação de NL e pagamento",
}

SUBSTEP_ORDER: dict[StepKey, tuple[SubstepKey, ...]] = {
    StepKey.MEASUREMENT: (
        SubstepKey.PEDIDO,
        SubstepKey.FRS,
        SubstepKey.RM,
        SubstepKey.NL,
    ),
    StepKey.POST_MEASUREMENT: (
        SubstepKey.NL_APPROVAL,
        SubstepKey.PAYMENT_RELEASE,
        SubstepKey.SUPPLIER_DOCUMENTS,
    ),
}

SUBSTEP_LABELS: dict[SubstepKey, str] = {
    SubstepKey.PEDIDO: "Pedido",
    SubstepKey.FRS: "FRS",
    SubstepKey.RM: "RM",
    SubstepKey.NL: "NL",
    SubstepKey.NL_APPROVAL: "Aprovação de NL pelo gerente",
    SubstepKey.PAYMENT_RELEASE: "Liberação de pagamento para os funcionários",
    SubstepKey.SUPPLIER_DOCUMENTS: "Envio de documento para os fornecedores",
}
