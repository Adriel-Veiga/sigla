from enum import StrEnum


class StepKey(StrEnum):
    RO = "RO"
    REPORT = "REPORT"
    APPROVAL = "APPROVAL"
    MEASUREMENT = "MEASUREMENT"
    FRS = "FRS"
    RM = "RM"
    ANL = "ANL"


class StepStatus(StrEnum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


STEP_ORDER: tuple[StepKey, ...] = (
    StepKey.RO,
    StepKey.REPORT,
    StepKey.APPROVAL,
    StepKey.MEASUREMENT,
    StepKey.FRS,
    StepKey.RM,
    StepKey.ANL,
)

STEP_LABELS: dict[StepKey, str] = {
    StepKey.RO: "Cálculo & RO",
    StepKey.REPORT: "Relatório consolidado",
    StepKey.APPROVAL: "Aprovação gerencial",
    StepKey.MEASUREMENT: "Medição & SAP",
    StepKey.FRS: "Criação da FRS",
    StepKey.RM: "Criação do RM",
    StepKey.ANL: "Emissão do NL",
}
