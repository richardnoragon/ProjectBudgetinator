import logging
from PyQt6.QtWidgets import QDialog, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt

"""
Partner editing functions for working with Excel workbooks.
"""

# Local imports
from utils.error_handler import ExceptionHandler
from utils.security_validator import SecurityValidator, InputSanitizer
from handlers.base_handler import BaseHandler, ValidationResult, OperationResult
from logger import get_structured_logger, LogContext

# Create exception handler instance
exception_handler = ExceptionHandler()

# Create structured logger for this module
logger = get_structured_logger("handlers.edit_partner")


def read_partner_data_from_worksheet(worksheet):
    """
    Read partner data from Excel worksheet using the same cell mappings as add_partner_handler.
    
    Args:
        worksheet: openpyxl worksheet object
        
    Returns:
        dict: Dictionary containing all partner data from the worksheet
    """
    partner_data = {}
    
    try:
        # Basic partner information (same as add_partner_handler lines 614-626)
        basic_fields = [
            ('project_partner_number', 'D2'),
            ('partner_acronym', 'D3'),
            ('partner_identification_code', 'D4'),
            ('name_of_beneficiary', 'D5'),
            ('country', 'D6'),
            ('role', 'D7')
        ]
        
        for field_key, cell_ref in basic_fields:
            cell_value = worksheet[cell_ref].value
            partner_data[field_key] = str(cell_value or '')
            logger.debug(f"Read {field_key} from cell {cell_ref}: '{partner_data[field_key]}'")
        
        # WP values (same as add_partner_handler lines 630-639)
        wp_fields = {
            'wp1': 'C18', 'wp2': 'D18', 'wp3': 'E18', 'wp4': 'F18',
            'wp5': 'G18', 'wp6': 'H18', 'wp7': 'I18', 'wp8': 'J18',
            'wp9': 'K18', 'wp10': 'L18', 'wp11': 'M18', 'wp12': 'N18',
            'wp13': 'O18', 'wp14': 'P18', 'wp15': 'Q18'
        }
        for wp_key, cell_ref in wp_fields.items():
            cell_value = worksheet[cell_ref].value
            if cell_value is not None:
                try:
                    partner_data[wp_key] = float(cell_value)
                except (ValueError, TypeError):
                    partner_data[wp_key] = 0.0
            else:
                partner_data[wp_key] = 0.0
            logger.debug(f"Read {wp_key} from cell {cell_ref}: {partner_data[wp_key]}")
        
        # Subcontractor information (same as add_partner_handler lines 641-658)
        subcontractor_fields = [
            ('name_subcontractor_1', 'D22'),
            ('sum_subcontractor_1', 'F22'),
            ('explanation_subcontractor_1', 'G22'),
            ('name_subcontractor_2', 'D23'),
            ('sum_subcontractor_2', 'F23'),
            ('explanation_subcontractor_2', 'G23')
        ]
        
        for field_key, cell_ref in subcontractor_fields:
            cell_value = worksheet[cell_ref].value
            partner_data[field_key] = str(cell_value or '')
            logger.debug(f"Read {field_key} from cell {cell_ref}: '{partner_data[field_key]}'")
        
        # Financial information (same as add_partner_handler lines 661-677)
        financial_fields = [
            ('sum_travel', 'F28'),
            ('sum_equipment', 'F29'),
            ('sum_other', 'F30'),
            ('sum_financial_support', 'F35'),
            ('sum_internal_goods', 'F36'),
            ('sum_income_generated', 'F42'),
            ('sum_financial_contributions', 'F43'),
            ('sum_own_resources', 'F44')
        ]
        for field_key, value_cell in financial_fields:
            cell_value = worksheet[value_cell].value
            if cell_value is not None:
                partner_data[field_key] = str(cell_value)
            else:
                partner_data[field_key] = ''
            logger.debug(f"Read {field_key} from cell {value_cell}: '{partner_data[field_key]}'")
        
        # Explanation fields (same as add_partner_handler lines 680-691)
        explanation_fields = [
            ('explanation_travel', 'G28'),
            ('explanation_equipment', 'G29'),
            ('explanation_other', 'G30'),
            ('explanation_financial_support', 'G35'),
            ('explanation_internal_goods', 'G36'),
            ('explanation_income_generated', 'G42'),
            ('explanation_financial_contributions', 'G43'),
            ('explanation_own_resources', 'G44')
        ]
        for field_key, value_cell in explanation_fields:
            cell_value = worksheet[value_cell].value
            partner_data[field_key] = str(cell_value or '')
            logger.debug(f"Read {field_key} from cell {value_cell}: '{partner_data[field_key]}'")
        
        logger.info("Successfully read partner data from worksheet",
                   partner_number=partner_data.get('project_partner_number'),
                   partner_acronym=partner_data.get('partner_acronym'),
                   field_count=len(partner_data))
        
        # Special debug log for financial support since that was the original question
        logger.info("Financial support data origin",
                   sum_financial_support_cell="F35",
                   sum_financial_support_value=partner_data.get('sum_financial_support', ''),
                   explanation_financial_support_cell="G35",
                   explanation_financial_support_value=partner_data.get('explanation_financial_support', ''))
        
    except Exception as e:
        logger.error("Error reading partner data from worksheet", error=str(e))
        # Return empty data on error
        partner_data = {}
    
    return partner_data


def write_partner_data_to_worksheet(worksheet, partner_data):
    """
    Write partner data to Excel worksheet using the same cell mappings as add_partner_handler.
    
    Args:
        worksheet: openpyxl worksheet object
        partner_data: Dictionary containing partner data to write
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Basic partner information (same as add_partner_handler lines 614-626)
        basic_fields = [
            ('project_partner_number', 'D2'),
            ('partner_acronym', 'D3'),
            ('partner_identification_code', 'D4'),
            ('name_of_beneficiary', 'D5'),
            ('country', 'D6'),
            ('role', 'D7')
        ]
        
        for field_key, cell_ref in basic_fields:
            value = partner_data.get(field_key, '')
            worksheet[cell_ref] = value
            logger.debug(f"Wrote {field_key} to cell {cell_ref}: '{value}'")
        
        # WP values (same as add_partner_handler lines 630-639)
        wp_fields = {
            'wp1': 'C18', 'wp2': 'D18', 'wp3': 'E18', 'wp4': 'F18',
            'wp5': 'G18', 'wp6': 'H18', 'wp7': 'I18', 'wp8': 'J18',
            'wp9': 'K18', 'wp10': 'L18', 'wp11': 'M18', 'wp12': 'N18',
            'wp13': 'O18', 'wp14': 'P18', 'wp15': 'Q18'
        }
        # Write WP values with proper zero vs empty distinction
        from ..validation import format_value_for_excel
        for wp_key, cell_ref in wp_fields.items():
            value = partner_data.get(wp_key)  # Can be None, 0.0, or other number
            formatted_value = format_value_for_excel(value)
            worksheet[cell_ref] = formatted_value
            # Only apply number format if there's actually a numeric value
            if formatted_value is not None and isinstance(formatted_value, (int, float)):
                worksheet[cell_ref].number_format = '#,##0.00'
            logger.debug(f"Wrote {wp_key} to cell {cell_ref}: {worksheet[cell_ref].value}")
        
        # Subcontractor information (same as add_partner_handler lines 641-658)
        subcontractor_fields = [
            ('name_subcontractor_1', 'D22'),
            ('sum_subcontractor_1', 'F22'),
            ('explanation_subcontractor_1', 'G22'),
            ('name_subcontractor_2', 'D23'),
            ('sum_subcontractor_2', 'F23'),
            ('explanation_subcontractor_2', 'G23')
        ]
        
        for field_key, cell_ref in subcontractor_fields:
            value = partner_data.get(field_key, '')
            worksheet[cell_ref] = value
            logger.debug(f"Wrote {field_key} to cell {cell_ref}: '{value}'")
        
        # Financial information (same as add_partner_handler lines 661-677)
        financial_fields = [
            ('sum_travel', 'F28'),
            ('sum_equipment', 'F29'),
            ('sum_other', 'F30'),
            ('sum_financial_support', 'F35'),
            ('sum_internal_goods', 'F36'),
            ('sum_income_generated', 'F42'),
            ('sum_financial_contributions', 'F43'),
            ('sum_own_resources', 'F44')
        ]
        # Write financial values with proper zero vs empty distinction
        for field_key, value_cell in financial_fields:
            value = partner_data.get(field_key)  # Can be None, number, or string
            formatted_value = format_value_for_excel(value)
            worksheet[value_cell] = formatted_value
            # Only apply number format if there's actually a numeric value
            if formatted_value is not None and isinstance(formatted_value, (int, float)):
                worksheet[value_cell].number_format = '#,##0.00'
            logger.debug(f"Wrote {field_key} to cell {value_cell}: '{worksheet[value_cell].value}'")
        
        # Explanation fields (same as add_partner_handler lines 680-691)
        explanation_fields = [
            ('explanation_travel', 'G28'),
            ('explanation_equipment', 'G29'),
            ('explanation_other', 'G30'),
            ('explanation_financial_support', 'G35'),
            ('explanation_internal_goods', 'G36'),
            ('explanation_income_generated', 'G42'),
            ('explanation_financial_contributions', 'G43'),
            ('explanation_own_resources', 'G44')
        ]
        for field_key, value_cell in explanation_fields:
            value = partner_data.get(field_key, '')
            worksheet[value_cell] = value
            logger.debug(f"Wrote {field_key} to cell {value_cell}: '{value}'")
        
        logger.info("Successfully wrote partner data to worksheet",
                   partner_number=partner_data.get('project_partner_number'),
                   partner_acronym=partner_data.get('partner_acronym'),
                   field_count=len(partner_data))
        
        # Special debug log for financial support since that was the original question
        logger.info("Financial support data written",
                   sum_financial_support_cell="F35",
                   sum_financial_support_value=partner_data.get('sum_financial_support', ''),
                   explanation_financial_support_cell="G35",
                   explanation_financial_support_value=partner_data.get('explanation_financial_support', ''))
        
        return True
        
    except Exception as e:
        logger.error("Error writing partner data to worksheet", error=str(e))
        return False


class EditPartnerDialog(QDialog):
    """PyQt6 stub for EditPartnerDialog — full implementation in M10.

    Args:
        parent: Parent widget.
    """

    def __init__(self, parent=None, *args, **kwargs) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Partner")
        self.result = None
        self.resize(400, 300)
        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel(
                "EditPartnerDialog — full implementation in M10.",
                alignment=Qt.AlignmentFlag.AlignCenter,
            )
        )
        logging.getLogger(__name__).warning(
            "EditPartnerDialog: full implementation deferred to M10"
        )
