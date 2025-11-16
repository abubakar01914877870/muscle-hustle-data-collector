"""Export manager for generating CSV and PDF reports of gym data."""

import os
import logging
from datetime import datetime
from typing import List, Optional
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.platypus.flowables import KeepTogether
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from modules.models import GymData


logger = logging.getLogger(__name__)


class ExportManager:
    """Manages export of gym data to CSV and PDF formats."""
    
    def __init__(self, output_directory: str = "./output"):
        """
        Initialize the ExportManager.
        
        Args:
            output_directory: Directory where export files will be saved
        """
        self.output_directory = output_directory
        self._ensure_output_directory()
    
    def _ensure_output_directory(self) -> None:
        """Create output directory if it doesn't exist."""
        try:
            Path(self.output_directory).mkdir(parents=True, exist_ok=True)
            logger.info(f"Output directory ready: {self.output_directory}")
        except Exception as e:
            logger.error(f"Failed to create output directory: {e}")
            raise
    
    def _generate_filename(self, postcode: str, extension: str) -> str:
        """
        Generate filename with postcode and timestamp.
        
        Args:
            postcode: Postcode used in the search
            extension: File extension (csv or pdf)
        
        Returns:
            str: Generated filename
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # Sanitize postcode for filename (remove spaces, special chars)
        safe_postcode = postcode.replace(" ", "_").replace("/", "-")
        return f"gym_data_{safe_postcode}_{timestamp}.{extension}"
    
    def _get_file_path(self, postcode: str, extension: str) -> str:
        """
        Get full file path for export file.
        
        Args:
            postcode: Postcode used in the search
            extension: File extension (csv or pdf)
        
        Returns:
            str: Full file path
        """
        filename = self._generate_filename(postcode, extension)
        return os.path.join(self.output_directory, filename)

    def _extract_phone_from_address(self, address: str) -> tuple:
        """
        Extract phone number from address text.
        
        Args:
            address: Address text that may contain phone number
            
        Returns:
            tuple: (phone_number, cleaned_address)
        """
        import re
        
        if not isinstance(address, str):
            return None, address
        
        # Bangladesh phone number patterns
        patterns = [
            r'Phone:\s*(\+?880\s?1[3-9]\d{2}[-\s]?\d{3}[-\s]?\d{3})',  # Phone: +880 1XXX-XXX-XXX
            r'Phone:\s*(01[3-9]\d{2}[-\s]?\d{3}[-\s]?\d{3})',          # Phone: 01XXX-XXX-XXX
            r'\+880\s?1[3-9]\d{2}[-\s]?\d{3}[-\s]?\d{3}',              # +880 1XXX-XXX-XXX
            r'880\s?1[3-9]\d{2}[-\s]?\d{3}[-\s]?\d{3}',                # 880 1XXX-XXX-XXX
            r'01[3-9]\d{2}[-\s]?\d{3}[-\s]?\d{3}',                     # 01XXX-XXX-XXX
            r'01[3-9]\d{8}',                                           # 01XXXXXXXXX
        ]
        
        phone = None
        cleaned_address = address
        
        for pattern in patterns:
            match = re.search(pattern, address)
            if match:
                phone = match.group(1) if match.lastindex else match.group(0)
                # Remove the phone number from address
                cleaned_address = re.sub(r'\s*\|\s*Phone:\s*[^\|]+\|?', '', address)
                cleaned_address = cleaned_address.replace(phone, '').strip()
                # Clean up extra pipes and spaces
                cleaned_address = re.sub(r'\s*\|\s*\|', ' |', cleaned_address)
                cleaned_address = re.sub(r'^\s*\|\s*', '', cleaned_address)
                cleaned_address = re.sub(r'\s*\|\s*$', '', cleaned_address)
                cleaned_address = cleaned_address.strip()
                break
        
        return phone, cleaned_address
    
    def export_to_csv(self, gym_data_list: List[GymData], postcode: str) -> str:
        """
        Export gym data to CSV file.
        
        Args:
            gym_data_list: List of GymData objects to export
            postcode: Postcode used in the search
        
        Returns:
            str: Full path to the created CSV file
        
        Raises:
            Exception: If export fails due to file write errors or other issues
        """
        try:
            # Convert gym data to list of dictionaries
            data_dicts = [gym.to_dict() for gym in gym_data_list]
            
            # Create DataFrame with explicit column order
            columns = [
                'name', 'address', 'phone', 'website', 'hours',
                'amenities', 'pricing', 'rating', 'review_count',
                'reviews_summary', 'source_url'
            ]
            
            df = pd.DataFrame(data_dicts, columns=columns)
            
            # Extract phone numbers from address field
            logger.info("Extracting phone numbers from address field...")
            phones_extracted = 0
            for idx, row in df.iterrows():
                address = row['address']
                current_phone = row['phone']
                
                # Only extract if Phone is "Not Available" and Address contains phone
                if (current_phone == 'Not Available' or pd.isna(current_phone)) and isinstance(address, str):
                    phone, cleaned_address = self._extract_phone_from_address(address)
                    
                    if phone:
                        df.at[idx, 'phone'] = phone
                        df.at[idx, 'address'] = cleaned_address
                        phones_extracted += 1
            
            if phones_extracted > 0:
                logger.info(f"Extracted {phones_extracted} phone numbers from addresses")
            
            # Rename columns to more readable headers
            df.columns = [
                'Name', 'Address', 'Phone', 'Website', 'Hours',
                'Amenities', 'Pricing', 'Rating', 'Review Count',
                'Reviews Summary', 'Source URL'
            ]
            
            # Get file path
            file_path = self._get_file_path(postcode, 'csv')
            
            # Export to CSV with UTF-8 encoding and proper quoting
            df.to_csv(
                file_path,
                index=False,
                encoding='utf-8',
                quoting=1  # QUOTE_ALL
            )
            
            logger.info(f"CSV export successful: {file_path}")
            return file_path
            
        except PermissionError as e:
            error_msg = f"Permission denied when writing CSV file: {e}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except OSError as e:
            error_msg = f"Disk space or I/O error when writing CSV file: {e}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except Exception as e:
            error_msg = f"Failed to export CSV: {e}"
            logger.error(error_msg)
            raise Exception(error_msg)

    def export_to_pdf(self, gym_data_list: List[GymData], postcode: str) -> str:
        """
        Export gym data to PDF file.
        
        Args:
            gym_data_list: List of GymData objects to export
            postcode: Postcode used in the search
        
        Returns:
            str: Full path to the created PDF file
        
        Raises:
            Exception: If export fails due to file write errors or other issues
        """
        try:
            file_path = self._get_file_path(postcode, 'pdf')
            
            # Create PDF document
            doc = SimpleDocTemplate(
                file_path,
                pagesize=letter,
                rightMargin=0.75*inch,
                leftMargin=0.75*inch,
                topMargin=1*inch,
                bottomMargin=0.75*inch
            )
            
            # Container for PDF elements
            elements = []
            
            # Define styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1a1a1a'),
                spaceAfter=12,
                alignment=TA_CENTER
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=6,
                spaceBefore=12
            )
            
            normal_style = styles['Normal']
            
            # Add header
            title = Paragraph("Gym Information Report", title_style)
            elements.append(title)
            
            # Add metadata
            metadata_text = f"<b>Postcode:</b> {postcode}<br/><b>Generated:</b> {datetime.now().strftime('%B %d, %Y at %H:%M')}<br/><b>Total Gyms:</b> {len(gym_data_list)}"
            metadata = Paragraph(metadata_text, normal_style)
            elements.append(metadata)
            elements.append(Spacer(1, 0.3*inch))
            
            # Add each gym as a section
            for idx, gym in enumerate(gym_data_list, 1):
                gym_elements = self._create_gym_section(gym, idx, heading_style, normal_style)
                elements.extend(gym_elements)
                
                # Add page break after each gym except the last one
                if idx < len(gym_data_list):
                    elements.append(PageBreak())
            
            # Build PDF with page numbers
            doc.build(elements, onFirstPage=self._add_page_number, onLaterPages=self._add_page_number)
            
            logger.info(f"PDF export successful: {file_path}")
            return file_path
            
        except PermissionError as e:
            error_msg = f"Permission denied when writing PDF file: {e}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except OSError as e:
            error_msg = f"Disk space or I/O error when writing PDF file: {e}"
            logger.error(error_msg)
            raise Exception(error_msg)
        except Exception as e:
            error_msg = f"Failed to export PDF: {e}"
            logger.error(error_msg)
            raise Exception(error_msg)
    
    def _create_gym_section(self, gym: GymData, index: int, heading_style, normal_style) -> List:
        """
        Create PDF elements for a single gym section.
        
        Args:
            gym: GymData object
            index: Gym number
            heading_style: Style for headings
            normal_style: Style for normal text
        
        Returns:
            List of PDF flowable elements
        """
        elements = []
        
        # Gym name as heading
        gym_heading = Paragraph(f"{index}. {gym.name}", heading_style)
        elements.append(gym_heading)
        
        # Create table data for gym information
        data = [
            ['Address:', gym.address if gym.address else 'Not Available'],
            ['Phone:', gym.phone if gym.phone else 'Not Available'],
            ['Website:', gym.website if gym.website else 'Not Available'],
            ['Hours:', gym.hours if gym.hours else 'Not Available'],
            ['Amenities:', '; '.join(gym.amenities) if gym.amenities else 'Not Available'],
            ['Pricing:', gym.pricing if gym.pricing else 'Not Available'],
            ['Rating:', f"{gym.rating}/5.0" if gym.rating is not None else 'Not Available'],
            ['Review Count:', str(gym.review_count) if gym.review_count is not None else 'Not Available'],
            ['Reviews Summary:', gym.reviews_summary if gym.reviews_summary else 'Not Available'],
        ]
        
        # Create table
        table = Table(data, colWidths=[1.5*inch, 5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _add_page_number(self, canvas, doc):
        """
        Add page number to PDF footer.
        
        Args:
            canvas: ReportLab canvas object
            doc: Document object
        """
        page_num = canvas.getPageNumber()
        text = f"Page {page_num}"
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.drawRightString(7.5*inch, 0.5*inch, text)
        canvas.restoreState()
