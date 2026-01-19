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


        # Text report generation disabled per user request
        # self.save_text_report(normalized_list)
        return normalized_list

if __name__ == "__main__":
    norm = Normalizer()
    norm.normalize()
