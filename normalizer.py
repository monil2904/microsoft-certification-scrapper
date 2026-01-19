import json
import os
from models import Credential

class Normalizer:
    def __init__(self, output_file="output/credentials.json"):
        self.output_file = output_file
        
    def normalize_level(self, levels):
        if not levels:
            return "Unknown"
        # Priority mapping: Advanced/Expert > Intermediate > Beginner
        l_str = str(levels).lower()
        if "advanced" in l_str or "expert" in l_str:
            return "Expert"
        if "intermediate" in l_str:
            return "Associate"
        if "beginner" in l_str:
            return "Fundamental"
        # Fallback to first item capitalized
        return levels[0] if isinstance(levels, list) and levels else "Unknown"

    def normalize_type(self, types):
        # Prefer "Certification" or "Exam"
        if not types:
            return "Unknown"
        unique_types = set(types) if isinstance(types, list) else {types}
        
        if "Certification" in unique_types:
            return "Certification"
        if "Exam" in unique_types:
            return "Exam"
        if "Applied Skill" in unique_types:
            return "Applied Skill"
        if "Badge" in unique_types:
            return "Badge"
            
        return list(unique_types)[0] if unique_types else "Unknown"

    def process_data(self, raw_data):
        normalized_list = []
        print(f"Normalizing {len(raw_data)} records from memory...")
        
        for item in raw_data:
            # ID: Prefer exam_display_name, else uid
            c_id = item.get("exam_display_name")
            if not c_id:
                # Attempt to extract from UID if it looks like an ID (e.g., "exam.az-900")
                uid = item.get("uid", "")
                if "." in uid:
                    parts = uid.split(".")
                    if len(parts) > 1 and len(parts[1]) < 10:
                        c_id = parts[1].upper()
                    else:
                        c_id = uid
                else:
                    c_id = uid
            # ID: Prefer exam_display_name, else uid
            c_id = item.get("exam_display_name")
            if not c_id:
                # Attempt to extract from UID if it looks like an ID (e.g., "exam.az-900")
                uid = item.get("uid", "")
                if "." in uid:
                    parts = uid.split(".")
                    if len(parts) > 1 and len(parts[1]) < 10:
                        c_id = parts[1].upper()
                    else:
                        c_id = uid
                else:
                    c_id = uid

            # Name
            name = item.get("title", "Unknown Credential")

            # Type
            c_type = self.normalize_type(item.get("display_credential_types"))

            # Level
            level = self.normalize_level(item.get("display_levels"))

            # Role (Join first 2 or just primary)
            roles = item.get("display_roles", [])
            role = roles[0] if roles else "Unknown"

            # Product
            products = item.get("display_products", [])
            product = products[0] if products else "Unknown"

            # Status (Assume Active unless hidden is true)
            # MS Learn API doesn't explicitly state "Retired" in the main object usually,
            # but sometimes there are flags. Defaulting to Active.
            status = "Active"
            if item.get("is_retired"): # Hypothetical check
                status = "Retired"
            # Note: "hidden" field in API often means not shown in browse, potentially retired.
            if item.get("hidden") is True:
                status = "Retired" # or at least not active public
                
            # URL
            url_suffix = item.get("url", "")
            full_url = f"https://learn.microsoft.com{url_suffix}" if url_suffix.startswith("/") else url_suffix

            cred = Credential(
                credential_id=c_id,
                name=name,
                credential_type=c_type,
                level=level,
                role=role,
                product=product,
                status=status,
                url=full_url
            )
            normalized_list.append(cred.to_dict())

        # Save as JSON
        os.makedirs(os.path.dirname(self.output_file), exist_ok=True)
        with open(self.output_file, 'w', encoding='utf-8') as f:
            json.dump(normalized_list, f, indent=2)
            
        print(f"Successfully normalized {len(normalized_list)} credentials.")
        print(f"Output saved to {self.output_file}")

        # Save as Tabular Text Report
        self.save_text_report(normalized_list)

    def save_text_report(self, data):
        # Create a unique filename with timestamp
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = os.path.join(os.path.dirname(self.output_file), f"all_credentials_{timestamp}.txt")
        
        # Define column widths
        widths = {
            "ID": 15,
            "Type": 15,
            "Level": 15,
            "Status": 10,
            "Name": 60,
            "Product": 20,
            "Role": 20
        }
        
        header = (
            f"{'ID'.ljust(widths['ID'])} | "
            f"{'Type'.ljust(widths['Type'])} | "
            f"{'Level'.ljust(widths['Level'])} | "
            f"{'Status'.ljust(widths['Status'])} | "
            f"{'Name'.ljust(widths['Name'])} | "
            f"{'Product'.ljust(widths['Product'])}"
        )
        separator = "-" * len(header)
        
        with open(report_file, "w", encoding="utf-8") as f:
            f.write("MICROSOFT LEARN CREDENTIALS REPORT\n")
            f.write("=" * len(header) + "\n\n")
            f.write(header + "\n")
            f.write(separator + "\n")
            
            for item in data:
                # Truncate fields if they are too long to maintain tabular structure
                c_id = str(item.get('credential_id', ''))[:widths['ID']-1]
                c_type = str(item.get('credential_type', ''))[:widths['Type']-1]
                level = str(item.get('level', ''))[:widths['Level']-1]
                status = str(item.get('status', ''))[:widths['Status']-1]
                name = str(item.get('name', ''))[:widths['Name']-1]
                product = str(item.get('product', ''))[:widths['Product']-1]
                
                line = (
                    f"{c_id.ljust(widths['ID'])} | "
                    f"{c_type.ljust(widths['Type'])} | "
                    f"{level.ljust(widths['Level'])} | "
                    f"{status.ljust(widths['Status'])} | "
                    f"{name.ljust(widths['Name'])} | "
                    f"{product.ljust(widths['Product'])}"
                )
                f.write(line + "\n")

            f.write("\n" + separator + "\n")
            f.write(f"Total Records: {len(data)}\n")
            
        print(f"Consolidated text report saved to {report_file}")

if __name__ == "__main__":
    norm = Normalizer()
    norm.normalize()
