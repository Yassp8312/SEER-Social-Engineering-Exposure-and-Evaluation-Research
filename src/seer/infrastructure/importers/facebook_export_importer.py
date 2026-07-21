"""Facebook export data importer for SEER."""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from bs4 import BeautifulSoup
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from seer.infrastructure.database.models import (
    ContentItem,
    EvidenceItem,
    CollectionRun,
)


class FacebookExportImporter:
    """Import data from Facebook export (HTML files)."""
    
    def __init__(self, session: Session, project_id: int, account_id: int):
        self.session = session
        self.project_id = project_id
        self.account_id = account_id
        self._counter = 0  # Global counter for unique IDs
    
    def _add_content_item(self, content_item: ContentItem, source_type: str) -> bool:
        """Add content item with duplicate handling. Returns True if added successfully."""
        # Check if item already exists
        existing = self.session.query(ContentItem).filter(
            ContentItem.platform_id == content_item.platform_id,
            ContentItem.account_id == content_item.account_id
        ).first()
        
        if existing:
            return False
        
        self.session.add(content_item)
        
        try:
            self.session.commit()
            self.session.refresh(content_item)
            
            # Create evidence item
            try:
                evidence_id = self._generate_evidence_id()
                evidence_item = EvidenceItem(
                    content_item_id=content_item.id,
                    evidence_id=evidence_id,
                    source_type=source_type,
                    platform="facebook",
                    collected_at=datetime.utcnow(),
                    method="import_facebook_export",
                )
                self.session.add(evidence_item)
                self.session.commit()
            except IntegrityError:
                # Evidence item already exists, but content item is fine
                self.session.rollback()
            
            return True
        except IntegrityError:
            # Content item already exists, skip it
            self.session.rollback()
            return False
    
    def import_from_directory(self, directory: Path) -> Dict[str, Any]:
        """Import data from Facebook export directory."""
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")
        
        # Create collection run
        collection_run = CollectionRun(
            project_id=self.project_id,
            account_id=self.account_id,
            method="import_facebook_export",
            started_at=datetime.utcnow(),
            status="running",
        )
        self.session.add(collection_run)
        self.session.commit()
        self.session.refresh(collection_run)
        
        # Import from different sources with detailed tracking
        items_imported = 0
        errors = 0
        duplicates = 0
        
        import_summary = {
            "facebook_friends": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "facebook_login_activity": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "facebook_following": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "facebook_profile_info": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "facebook_posts": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "facebook_comments": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "facebook_likes": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
        }
        
        try:
            # Import friends
            friends_file = directory / "connections" / "friends" / "your_friends.html"
            if friends_file.exists():
                result = self._import_friends(friends_file, collection_run.id)
                import_summary["facebook_friends"]["new"] = result["items_imported"]
                import_summary["facebook_friends"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import login activity
            login_file = directory / "security_and_login_information" / "where_you're_logged_in.html"
            if login_file.exists():
                result = self._import_login_activity(login_file, collection_run.id)
                import_summary["facebook_login_activity"]["new"] = result["items_imported"]
                import_summary["facebook_login_activity"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import followers
            followers_file = directory / "connections" / "followers" / "who_you've_followed.html"
            if followers_file.exists():
                result = self._import_followers(followers_file, collection_run.id)
                import_summary["facebook_following"]["new"] = result["items_imported"]
                import_summary["facebook_following"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import profile information
            profile_file = directory / "personal_information" / "profile_information" / "profile_information.html"
            if profile_file.exists():
                result = self._import_profile_information(profile_file, collection_run.id)
                import_summary["facebook_profile_info"]["new"] = result["items_imported"]
                import_summary["facebook_profile_info"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import own posts
            posts_file = directory / "your_facebook_activity" / "posts" / "your_posts__check_ins__photos_and_videos_1.html"
            if posts_file.exists():
                result = self._import_own_posts(posts_file, collection_run.id)
                import_summary["facebook_posts"]["new"] = result["items_imported"]
                import_summary["facebook_posts"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import comments
            comments_file = directory / "your_facebook_activity" / "comments_and_reactions" / "comments.html"
            if comments_file.exists():
                result = self._import_comments(comments_file, collection_run.id)
                import_summary["facebook_comments"]["new"] = result["items_imported"]
                import_summary["facebook_comments"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import likes
            likes_file = directory / "your_facebook_activity" / "comments_and_reactions" / "likes_and_reactions.html"
            if likes_file.exists():
                result = self._import_likes(likes_file, collection_run.id)
                import_summary["facebook_likes"]["new"] = result["items_imported"]
                import_summary["facebook_likes"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
        except Exception as e:
            errors += 1
            print(f"Error importing Facebook export: {e}")
        
        # Update collection run
        collection_run.finished_at = datetime.utcnow()
        collection_run.status = "completed"
        collection_run.items_imported = items_imported
        collection_run.errors = errors
        self.session.commit()
        
        return {
            "items_imported": items_imported,
            "errors": errors,
            "collection_run_id": collection_run.id,
            "import_summary": import_summary,
        }
    
    def _generate_evidence_id(self) -> str:
        """Generate a unique evidence ID."""
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        random_part = re.sub(r"[^a-zA-Z0-9]", "", str(hash(timestamp)))
        return f"FB-{timestamp}-{random_part[:8]}"
    
    def _import_friends(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import friends from Facebook export."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all friend entries (section with class _a6-g)
            friend_entries = soup.find_all('section', class_='_a6-g')
            
            for entry in friend_entries:
                try:
                    # Extract friend name from h2
                    name_element = entry.find('h2')
                    friend_name = name_element.get_text(strip=True) if name_element else "Unknown"
                    
                    # Extract friend date from footer
                    footer = entry.find('footer')
                    friend_date = None
                    if footer:
                        date_text = footer.get_text(strip=True)
                        friend_date = self._parse_facebook_date(date_text)
                    
                    content_item = ContentItem(
                        account_id=self.account_id,
                        collection_run_id=collection_run_id,
                        content_type="friend",
                        platform_id=f"friend_{friend_name}",
                        text=f"Friend: {friend_name}",
                        url=None,
                        published_at=friend_date,
                        collected_at=datetime.utcnow(),
                        visibility="public",
                        visibility_level="PRIVATE_EXPORT",
                        source_file=file_path.name,
                        is_own_post=False,
                    )
                    
                    if self._add_content_item(content_item, "friend"):
                        items_imported += 1
                        
                except Exception as e:
                    errors += 1
                    print(f"Error importing friend: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading friends file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_login_activity(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import login activity from Facebook export."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all login entries (section with class _a6-g)
            login_entries = soup.find_all('section', class_='_a6-g')
            
            for entry in login_entries:
                try:
                    # Extract device name from h2
                    device_element = entry.find('h2')
                    device_name = device_element.get_text(strip=True) if device_element else "Unknown"
                    
                    # Extract information from table
                    ip_address = None
                    creation_date = None
                    user_agent = None
                    location = None
                    
                    table = entry.find('table')
                    if table:
                        rows = table.find_all('tr')
                        for row in rows:
                            cells = row.find_all('td')
                            if len(cells) >= 2:
                                label = cells[0].get_text(strip=True)
                                value = cells[1].get_text(strip=True)
                                
                                if "Dirección IP" in label or "IP Address" in label:
                                    ip_address = value
                                elif "Creación" in label or "Creation" in label:
                                    creation_date = self._parse_facebook_date(value)
                                elif "Navegador" in label or "Browser" in label:
                                    user_agent = value
                                elif "Ubicación" in label or "Location" in label:
                                    location = value
                    
                    # Parse device information
                    device_info = self._parse_device_info(device_name, user_agent)
                    
                    # Create login activity text
                    login_text = f"Login from {device_info['device_type']}"
                    if device_info['device_name']:
                        login_text += f" ({device_info['device_name']})"
                    if location:
                        login_text += f" - Location: {location}"
                    if ip_address:
                        login_text += f" - IP: {ip_address}"
                    if user_agent:
                        login_text += f" - UA: {user_agent[:100]}"
                    
                    content_item = ContentItem(
                        account_id=self.account_id,
                        collection_run_id=collection_run_id,
                        content_type="login_activity",
                        platform_id=ip_address or device_name,
                        text=login_text,
                        url=None,
                        published_at=creation_date,
                        collected_at=datetime.utcnow(),
                        visibility="public",
                        visibility_level="SECURITY_PRIVATE",
                        source_file=file_path.name,
                        is_own_post=False,
                    )
                    
                    if self._add_content_item(content_item, "login_activity"):
                        items_imported += 1
                        
                except Exception as e:
                    errors += 1
                    print(f"Error importing login activity: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading login activity file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_followers(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import followers from Facebook export."""
        items_imported = 0
        errors = 0
        duplicates = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all follower entries (section with class _a6-g)
            follower_entries = soup.find_all('section', class_='_a6-g')
            
            print(f"Found {len(follower_entries)} follower entries")
            
            for entry in follower_entries:
                try:
                    self._counter += 1
                    # Extract follower name from h2
                    name_element = entry.find('h2')
                    follower_name = name_element.get_text(strip=True) if name_element else "Unknown"
                    
                    # Extract date from footer
                    footer = entry.find('footer')
                    follow_date = None
                    if footer:
                        date_text = footer.get_text(strip=True)
                        follow_date = self._parse_facebook_date(date_text)
                    
                    # Generate unique platform_id with global counter
                    platform_id = f"FB_following_{self._counter}"
                    
                    content_item = ContentItem(
                        account_id=self.account_id,
                        collection_run_id=collection_run_id,
                        content_type="facebook_following",
                        platform_id=platform_id,
                        text=f"Facebook Following: {follower_name}",
                        url=None,
                        published_at=follow_date,
                        collected_at=datetime.utcnow(),
                        visibility="public",
                        visibility_level="PRIVATE_EXPORT",
                        source_file=file_path.name,
                        is_own_post=False,
                    )
                    
                    if self._add_content_item(content_item, "facebook_following"):
                        items_imported += 1
                    else:
                        duplicates += 1
                        
                except Exception as e:
                    errors += 1
                    print(f"Error importing follower: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading followers file: {e}")
        
        print(f"Imported {items_imported} followers, {duplicates} duplicates, {errors} errors")
        return {"items_imported": items_imported, "errors": errors, "duplicates": duplicates}
    
    def _import_profile_information(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import profile information from Facebook export."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract profile information from table
            tables = soup.find_all('table')
            profile_data = {}
            
            for table in tables:
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all('td')
                    if len(cells) >= 2:
                        label = cells[0].get_text(strip=True)
                        value = cells[1].get_text(strip=True)
                        profile_data[label] = value
            
            if profile_data:
                # Create profile metadata content item
                profile_text = "Profile Information:\n"
                for key, value in profile_data.items():
                    profile_text += f"{key}: {value}\n"
                
                content_item = ContentItem(
                    account_id=self.account_id,
                    collection_run_id=collection_run_id,
                    content_type="profile_metadata",
                    platform_id="facebook_profile",
                    text=profile_text[:500],  # Limit text length
                    url=None,
                    published_at=datetime.utcnow(),
                    collected_at=datetime.utcnow(),
                    visibility="public",
                    visibility_level="PRIVATE_EXPORT",
                    source_file=file_path.name,
                    is_own_post=False,
                )
                
                if self._add_content_item(content_item, "profile_metadata"):
                    items_imported += 1
        
        except Exception as e:
            errors += 1
            print(f"Error reading profile information file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _parse_facebook_date(self, date_string: str) -> datetime:
        """Parse Facebook date format."""
        try:
            # Facebook format: "jul 20, 2026 4:23:19 pm"
            months = {
                'ene': 'Jan', 'feb': 'Feb', 'mar': 'Mar', 'abr': 'Apr',
                'may': 'May', 'jun': 'Jun', 'jul': 'Jul', 'ago': 'Aug',
                'sep': 'Sep', 'oct': 'Oct', 'nov': 'Nov', 'dic': 'Dec'
            }
            
            # Normalize Spanish month names
            for spanish, english in months.items():
                date_string = date_string.replace(spanish, english)
            
            # Try different formats
            formats = [
                "%b %d, %Y %I:%M:%S %p",
                "%B %d, %Y %I:%M:%S %p",
                "%b %d, %Y %H:%M:%S",
            ]
            
            for date_format in formats:
                try:
                    return datetime.strptime(date_string, date_format)
                except ValueError:
                    continue
            
            return None
        except Exception:
            return None
    
    def _parse_device_info(self, device_name: str, user_agent: str = None) -> Dict[str, str]:
        """Parse device information from device name and user agent."""
        device_info = {
            "device_type": "Unknown",
            "device_name": device_name,
            "os": None,
        }
        
        device_name_lower = device_name.lower() if device_name else ""
        
        # Detect device type from device name
        if "windows" in device_name_lower or "pc" in device_name_lower:
            device_info["device_type"] = "Windows"
            device_info["os"] = "Windows"
        elif "android" in device_name_lower or "tecno" in device_name_lower or "samsung" in device_name_lower:
            device_info["device_type"] = "Android"
            device_info["os"] = "Android"
        elif "iphone" in device_name_lower or "ios" in device_name_lower:
            device_info["device_type"] = "iOS"
            device_info["os"] = "iOS"
        elif "mac" in device_name_lower:
            device_info["device_type"] = "Mac"
            device_info["os"] = "macOS"
        elif "linux" in device_name_lower:
            device_info["device_type"] = "Linux"
            device_info["os"] = "Linux"
        
        return device_info
    
    def _import_own_posts(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import own posts from Facebook export."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all post entries (section with class _a6-g)
            post_entries = soup.find_all('section', class_='_a6-g')
            
            print(f"Found {len(post_entries)} post entries")
            
            for entry in post_entries:
                try:
                    self._counter += 1
                    # Extract post content from h2
                    title_element = entry.find('h2')
                    post_title = title_element.get_text(strip=True) if title_element else "Unknown"
                    
                    # Extract date from footer
                    footer = entry.find('footer')
                    post_date = None
                    if footer:
                        date_text = footer.get_text(strip=True)
                        post_date = self._parse_facebook_date(date_text)
                    
                    # Extract post text/content
                    content_div = entry.find('div', class_='_a6-p')
                    post_text = content_div.get_text(strip=True) if content_div else post_title
                    
                    # Generate unique platform_id with global counter
                    platform_id = f"FB_post_{self._counter}"
                    
                    content_item = ContentItem(
                        account_id=self.account_id,
                        collection_run_id=collection_run_id,
                        content_type="facebook_post",
                        platform_id=platform_id,
                        text=post_text[:500],  # Limit text length
                        url=None,
                        published_at=post_date,
                        collected_at=datetime.utcnow(),
                        visibility="public",
                        visibility_level="PUBLIC_POST",
                        source_file=file_path.name,
                        is_own_post=True,
                    )
                    
                    if self._add_content_item(content_item, "facebook_post"):
                        items_imported += 1
                        
                except Exception as e:
                    errors += 1
                    print(f"Error importing post: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading posts file: {e}")
        
        print(f"Imported {items_imported} posts with {errors} errors")
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_comments(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import comments from Facebook export."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all comment entries (section with class _a6-g)
            comment_entries = soup.find_all('section', class_='_a6-g')
            
            print(f"Found {len(comment_entries)} comment entries")
            
            for entry in comment_entries:
                try:
                    self._counter += 1
                    # Extract comment content from h2
                    title_element = entry.find('h2')
                    comment_title = title_element.get_text(strip=True) if title_element else "Unknown"
                    
                    # Extract date from footer
                    footer = entry.find('footer')
                    comment_date = None
                    if footer:
                        date_text = footer.get_text(strip=True)
                        comment_date = self._parse_facebook_date(date_text)
                    
                    # Extract comment text
                    content_div = entry.find('div', class_='_a6-p')
                    comment_text = content_div.get_text(strip=True) if content_div else comment_title
                    
                    # Generate unique platform_id with global counter
                    platform_id = f"FB_comment_{self._counter}"
                    
                    content_item = ContentItem(
                        account_id=self.account_id,
                        collection_run_id=collection_run_id,
                        content_type="facebook_comment",
                        platform_id=platform_id,
                        text=comment_text[:500],  # Limit text length
                        url=None,
                        published_at=comment_date,
                        collected_at=datetime.utcnow(),
                        visibility="public",
                        visibility_level="PUBLIC_COMMENT",
                        source_file=file_path.name,
                        is_own_post=True,
                    )
                    
                    if self._add_content_item(content_item, "facebook_comment"):
                        items_imported += 1
                        
                except Exception as e:
                    errors += 1
                    print(f"Error importing comment: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading comments file: {e}")
        
        print(f"Imported {items_imported} comments with {errors} errors")
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_likes(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import likes from Facebook export."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all like entries (section with class _a6-g)
            like_entries = soup.find_all('section', class_='_a6-g')
            
            print(f"Found {len(like_entries)} like entries")
            
            for entry in like_entries:
                try:
                    self._counter += 1
                    
                    # Extract information from table
                    reaction = None
                    url = None
                    author_name = None
                    
                    table = entry.find('table')
                    if table:
                        rows = table.find_all('tr')
                        for row in rows:
                            cells = row.find_all('td')
                            if len(cells) >= 2:
                                label = cells[0].get_text(strip=True)
                                value = cells[1].get_text(strip=True)
                                
                                if "Reacción" in label or "Reaction" in label:
                                    reaction = value
                                elif "Nombre" in label or "Name" in label:
                                    author_name = value
                                elif "URL" in label:
                                    link = cells[1].find('a')
                                    if link:
                                        url = link.get('href')
                    
                    # Extract date from footer
                    footer = entry.find('footer')
                    like_date = None
                    if footer:
                        date_text = footer.get_text(strip=True)
                        like_date = self._parse_facebook_date(date_text)
                    
                    # Create like text with extracted information
                    like_text = f"Like: {reaction or 'Me gusta'}"
                    if author_name:
                        like_text += f" - Author: {author_name}"
                    
                    # Generate unique platform_id with global counter
                    platform_id = f"FB_like_{self._counter}"
                    
                    content_item = ContentItem(
                        account_id=self.account_id,
                        collection_run_id=collection_run_id,
                        content_type="facebook_like",
                        platform_id=platform_id,
                        text=like_text,
                        url=url,
                        published_at=like_date,
                        collected_at=datetime.utcnow(),
                        visibility="public",
                        visibility_level="PUBLIC_INTERACTION",
                        source_file=file_path.name,
                        is_own_post=True,
                    )
                    
                    if self._add_content_item(content_item, "facebook_like"):
                        items_imported += 1
                        
                except Exception as e:
                    errors += 1
                    print(f"Error importing like: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading likes file: {e}")
        
        print(f"Imported {items_imported} likes with {errors} errors")
        return {"items_imported": items_imported, "errors": errors}
