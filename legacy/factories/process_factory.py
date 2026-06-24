from legacy.config.logger.logging import logger
from legacy.processes.ndays_ago import nDaysAgo
from legacy.processes.regular_query import RegularQuery
from legacy.processes.nMonths_ago import nMonthsAgo
from legacy.processes.per_unit import PerUnit
from legacy.processes.date_range import DateRange

class ProcessFactory:
    @staticmethod
    def getInstance(name, params):
        processes_instances = {
            'regular': RegularQuery,
            'nDaysAgo': nDaysAgo,
            'nMonthsAgo': nMonthsAgo,
            'perUnit': PerUnit,
            'dateRange': DateRange,
        }

        if name in processes_instances:
            return processes_instances[name](params)

        logger.error(f"{name} - Processo não encontrado!") 
        raise ValueError(f"{name} - Processo não encontrado!")
