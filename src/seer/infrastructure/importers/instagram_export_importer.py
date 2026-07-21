"""Instagram export data importer for SEER."""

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
    ContentType,
)


class InstagramExportImporter:
    """Import data from Instagram export (HTML files)."""
    
    def __init__(self, session: Session, project_id: int, account_id: int):
        self.session = session
        self.project_id = project_id
        self.account_id = account_id
    
    def _add_content_item(self, content_item: ContentItem, source_type: str) -> bool:
        """Add content item with duplicate handling. Returns True if added successfully."""
        self.session.add(content_item)
        
        try:
            self.session.commit()
            self.session.refresh(content_item)
            
            # Create evidence item
            evidence_id = self._generate_evidence_id()
            evidence_item = EvidenceItem(
                content_item_id=content_item.id,
                evidence_id=evidence_id,
                source_type=source_type,
                platform="instagram",
                collected_at=datetime.utcnow(),
                method="import_instagram_export",
            )
            self.session.add(evidence_item)
            self.session.commit()
            
            return True
        except IntegrityError:
            # Item already exists, skip it
            self.session.rollback()
            return False
    
    def import_from_directory(self, directory: Path) -> Dict[str, Any]:
        """Import data from Instagram export directory."""
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")
        
        # Create collection run
        collection_run = CollectionRun(
            project_id=self.project_id,
            account_id=self.account_id,
            method="import_instagram_export",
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
        processed = 0
        skipped = 0
        
        import_summary = {
            "liked_posts": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "comments": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "media": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "followers": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "following": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "close_friends": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "profile_searches": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "profile_info": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "own_posts": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "contacts": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
            "login_activity": {"processed": 0, "new": 0, "duplicates": 0, "errors": 0},
        }
        
        try:
            # Import liked posts
            liked_posts = directory / "your_instagram_activity" / "likes" / "liked_posts.html"
            if liked_posts.exists():
                result = self._import_liked_posts(liked_posts, collection_run.id)
                import_summary["liked_posts"]["new"] = result["items_imported"]
                import_summary["liked_posts"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import comments
            post_comments = directory / "your_instagram_activity" / "comments" / "post_comments_1.html"
            if post_comments.exists():
                result = self._import_post_comments(post_comments, collection_run.id)
                import_summary["comments"]["new"] = result["items_imported"]
                import_summary["comments"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import media posts
            media_dir = directory / "your_instagram_activity" / "media"
            if media_dir.exists():
                result = self._import_media_posts(media_dir, collection_run.id)
                import_summary["media"]["new"] = result["items_imported"]
                import_summary["media"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import followers (NEW - very important for social engineering analysis)
            followers_file = directory / "connections" / "followers_and_following" / "followers_1.html"
            if followers_file.exists():
                result = self._import_followers(followers_file, collection_run.id)
                import_summary["followers"]["new"] = result["items_imported"]
                import_summary["followers"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import following (NEW - interests and relationships)
            following_file = directory / "connections" / "followers_and_following" / "following.html"
            if following_file.exists():
                result = self._import_following(following_file, collection_run.id)
                import_summary["following"]["new"] = result["items_imported"]
                import_summary["following"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import close friends (NEW - strong relationships)
            close_friends_file = directory / "connections" / "followers_and_following" / "close_friends.html"
            if close_friends_file.exists():
                result = self._import_close_friends(close_friends_file, collection_run.id)
                import_summary["close_friends"]["new"] = result["items_imported"]
                import_summary["close_friends"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import recent searches (NEW - current interests)
            profile_searches = directory / "logged_information" / "recent_searches" / "profile_searches.html"
            if profile_searches.exists():
                result = self._import_profile_searches(profile_searches, collection_run.id)
                import_summary["profile_searches"]["new"] = result["items_imported"]
                import_summary["profile_searches"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import profile information (NEW - critical for SEER)
            profile_info_file = directory / "personal_information" / "personal_information" / "personal_information.html"
            if profile_info_file.exists():
                result = self._import_profile_information(profile_info_file, collection_run.id)
                import_summary["profile_info"]["new"] = result["items_imported"]
                import_summary["profile_info"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import own posts (NEW - very important for SEER - content user exposed)
            own_posts_file = directory / "your_instagram_activity" / "media" / "posts.html"
            if own_posts_file.exists():
                result = self._import_own_posts(own_posts_file, collection_run.id)
                import_summary["own_posts"]["new"] = result["items_imported"]
                import_summary["own_posts"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import contacts (NEW - network analysis)
            contacts_file = directory / "connections" / "contacts" / "synced_contacts.html"
            if contacts_file.exists():
                result = self._import_contacts(contacts_file, collection_run.id)
                import_summary["contacts"]["new"] = result["items_imported"]
                import_summary["contacts"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
            # Import login activity (NEW - device information)
            login_activity_file = directory / "security_and_login_information" / "login_and_profile_creation" / "login_activity.html"
            if login_activity_file.exists():
                result = self._import_login_activity(login_activity_file, collection_run.id)
                import_summary["login_activity"]["new"] = result["items_imported"]
                import_summary["login_activity"]["errors"] = result["errors"]
                items_imported += result["items_imported"]
                errors += result["errors"]
            
        except Exception as e:
            errors += 1
            print(f"Error importing Instagram export: {e}")
        
        # Update collection run
        collection_run.finished_at = datetime.utcnow()
        collection_run.status = "completed" if errors == 0 else "completed_with_errors"
        collection_run.items_collected = items_imported
        collection_run.errors = errors
        self.session.commit()
        
        # Display detailed import summary
        print(f"\n=== Instagram Import Summary ===")
        print(f"Total new items imported: {items_imported}")
        print(f"Total errors: {errors}")
        print(f"Collection run ID: {collection_run.id}")
        print(f"\n--- Detailed Breakdown ---")
        
        for source, stats in import_summary.items():
            if stats["new"] > 0 or stats["errors"] > 0:
                print(f"{source.replace('_', ' ').title()}:")
                print(f"  New: {stats['new']}")
                print(f"  Errors: {stats['errors']}")
        
        print(f"\n=== End of Import Summary ===\n")
        
        return {
            "items_imported": items_imported,
            "errors": errors,
            "collection_run_id": collection_run.id,
            "import_summary": import_summary,
        }
    
    def _import_liked_posts(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import liked posts from Instagram HTML file."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all URL links in the HTML (working approach)
            url_links = soup.find_all('a', href=True)
            
            for link in url_links:
                try:
                    url_text = link.get('href', '')
                    if url_text and 'instagram.com' in url_text:
                        # Find the parent container to extract additional info
                        parent_div = link.find_parent('div', class_='_a6-g')
                        
                        caption_text = ""
                        published_at = None
                        hashtags = []
                        owner_name = None
                        owner_username = None
                        external_urls = []
                        
                        if parent_div:
                            # Extract caption
                            caption_div = parent_div.find('td', string='Pie de foto')
                            if caption_div:
                                caption = caption_div.find_next_sibling('td')
                                if caption:
                                    caption_text = self._normalize_text(caption.get_text(strip=True))
                            
                            # Extract date
                            date_div = parent_div.find('div', class_='_3-94 _a6-o')
                            if date_div:
                                date_text = date_div.get_text(strip=True)
                                published_at = self._parse_instagram_date(date_text)
                            
                            # Extract hashtags
                            hashtag_section = parent_div.find('h2', string='Hashtags')
                            if hashtag_section:
                                hashtag_divs = hashtag_section.find_next_siblings('div', class_='_a6-p')
                                for hashtag_div in hashtag_divs:
                                    hashtag_name = hashtag_div.find('div', class_='_a6-p')
                                    if hashtag_name:
                                        hashtags.append(hashtag_name.get_text(strip=True))
                            
                            # Extract owner information
                            owner_section = parent_div.find('h2', string='Propietario')
                            if owner_section:
                                owner_table = owner_section.find_next('table')
                                if owner_table:
                                    name_row = owner_table.find('td', string='Nombre')
                                    if name_row:
                                        owner_name = name_row.find_next_sibling('td').get_text(strip=True)
                                    username_row = owner_table.find('td', string='Nombre de usuario')
                                    if username_row:
                                        owner_username = username_row.find_next_sibling('td').get_text(strip=True)
                            
                            # Extract external URLs
                            all_links = parent_div.find_all('a', href=True)
                            for link in all_links:
                                link_url = link.get('href', '')
                                if link_url and 'instagram.com' not in link_url:
                                    external_urls.append(link_url)
                            
                            # Extract mentions from caption text
                            mentioned_users = self._extract_mentions(caption_text)
                        
                        # Create content item with enhanced fields
                        content_item = ContentItem(
                            account_id=self.account_id,
                            collection_run_id=collection_run_id,
                            content_type=ContentType.POST.value,
                            platform_id=url_text.split('/')[-2] if url_text else None,
                            text=caption_text,
                            url=url_text,
                            published_at=published_at,  # Use original Instagram date
                            collected_at=datetime.utcnow(),  # Import date
                            visibility="public",
                            visibility_level="PRIVATE_EXPORT",  # Likes are private data
                            hashtags=json.dumps(hashtags) if hashtags else None,
                            external_urls=json.dumps(external_urls) if external_urls else None,
                            owner_name=owner_name,
                            owner_username=owner_username,
                            mentioned_users=json.dumps(mentioned_users) if mentioned_users else None,
                            source_file=file_path.name,
                            is_own_post=False,  # These are liked posts, not own posts
                        )
                        
                        if self._add_content_item(content_item, ContentType.POST.value):
                            items_imported += 1
                except Exception as e:
                    errors += 1
                    print(f"Error importing liked post: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading liked posts file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_post_comments(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import post comments from Instagram HTML file with enhanced metadata."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all comment entries (div with class _a6-g)
            comment_entries = soup.find_all('div', class_='_a6-g')
            
            for entry in comment_entries:
                try:
                    # Extract comment text - structure is different: label and value in same cell
                    # Find all td cells with class _a6_q
                    all_cells = entry.find_all('td', class_='_a6_q')
                    comment_text = None
                    owner_name = None
                    target_post_url = None
                    
                    for cell in all_cells:
                        cell_text = cell.get_text(strip=True)
                        if 'Comment' in cell_text:
                            # Get the nested div for the actual comment text
                            comment_div = cell.find('div')
                            if comment_div:
                                nested_divs = comment_div.find_all('div')
                                if nested_divs:
                                    comment_text = self._normalize_text(nested_divs[0].get_text(strip=True))
                                else:
                                    comment_text = self._normalize_text(comment_div.get_text(strip=True))
                                    if 'Comment' in comment_text:
                                        comment_text = comment_text.replace('Comment', '').strip()
                        elif 'Media Owner' in cell_text:
                            # Extract media owner
                            owner_div = cell.find('div')
                            if owner_div:
                                nested_divs = owner_div.find_all('div')
                                if nested_divs:
                                    owner_name = nested_divs[0].get_text(strip=True)
                                else:
                                    owner_name = owner_div.get_text(strip=True)
                                    if 'Media Owner' in owner_name:
                                        owner_name = owner_name.replace('Media Owner', '').strip()
                    
                    if not comment_text:
                        continue
                    
                    # Extract time
                    time_cell = entry.find('td', class_='_a6_q', string='Time')
                    published_at = None
                    if time_cell:
                        # Time is in the next sibling td
                        time_value_cell = time_cell.find_next_sibling('td')
                        if time_value_cell:
                            time_text = time_value_cell.get_text(strip=True)
                            published_at = self._parse_instagram_date(time_text)
                    
                    # Create content item with enhanced fields
                    content_item = ContentItem(
                        account_id=self.account_id,
                        collection_run_id=collection_run_id,
                        content_type=ContentType.COMMENT.value,
                        platform_id=None,
                        text=f"Comment by {owner_name or 'Unknown'}: {comment_text}",
                        url=None,
                        published_at=published_at,
                        collected_at=datetime.utcnow(),
                        visibility="public",
                        visibility_level="PRIVATE_EXPORT",  # Comments are private activity
                        target_post_url=target_post_url,
                        target_owner=owner_name,
                        source_file=file_path.name,
                        is_own_post=False,
                    )
                    
                    if self._add_content_item(content_item, ContentType.COMMENT.value):
                        items_imported += 1
                except Exception as e:
                    errors += 1
                    print(f"Error importing comment: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading comments file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_media_posts(self, media_dir: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import media posts from Instagram media directory."""
        items_imported = 0
        errors = 0
        
        try:
            # Import from posts subdirectory
            posts_dir = media_dir / "posts"
            if posts_dir.exists():
                for media_file in posts_dir.iterdir():
                    if media_file.is_file() and media_file.suffix in ['.jpg', '.jpeg', '.png', '.webp', '.mp4']:
                        try:
                            # Extract post ID from filename
                            post_id = media_file.stem
                            
                            # Create content item for media
                            content_item = ContentItem(
                                account_id=self.account_id,
                                collection_run_id=collection_run_id,
                                content_type=ContentType.POST.value,
                                platform_id=post_id,
                                text=f"Media file: {media_file.name}",
                                url=f"https://www.instagram.com/p/{post_id}/",
                                published_at=datetime.utcnow(),
                                collected_at=datetime.utcnow(),
                                visibility="public",
                            )
                            
                            if self._add_content_item(content_item, ContentType.POST.value):
                                items_imported += 1
                        except Exception as e:
                            errors += 1
                            print(f"Error importing media file {media_file.name}: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading media directory: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _extract_mentions(self, text: str) -> List[str]:
        """Extract @mentions from text."""
        if not text:
            return []
        
        # Pattern to match @username (letters, numbers, underscores, dots)
        mentions = re.findall(r'@([a-zA-Z0-9_.]+)', text)
        return list(set(mentions))  # Remove duplicates
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text encoding to fix UTF-8/Windows-1252 issues."""
        if not text:
            return text
        
        try:
            # Try to fix common encoding issues (mojibake)
            # This handles cases where UTF-8 was decoded as Windows-1252 or similar
            if 'â' in text or '€' in text or '‚' in text:
                # Common mojibake patterns
                text = text.encode('latin1').decode('utf-8')
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
        
        # Normalize Unicode characters
        import unicodedata
        text = unicodedata.normalize('NFKC', text)
        
        return text
    
    def _parse_instagram_date(self, date_string: str) -> datetime:
        """Parse Instagram date string to datetime with multiple format support."""
        if not date_string:
            return None
            
        # Instagram dates can be in various formats:
        # Spanish: "jul. 13, 2026 6:55 am", "sept. 04, 2021 6:45 pm"
        # English: "July 13, 2026 6:55 am"
        # Other formats possible
        
        try:
            # Replace Spanish month abbreviations (with and without period)
            month_map = {
                'ene.': 'Jan', 'ene': 'Jan',
                'feb.': 'Feb', 'feb': 'Feb',
                'mar.': 'Mar', 'mar': 'Mar',
                'abr.': 'Apr', 'abr': 'Apr',
                'may.': 'May', 'may': 'May',
                'jun.': 'Jun', 'jun': 'Jun',
                'jul.': 'Jul', 'jul': 'Jul',
                'ago.': 'Aug', 'ago': 'Aug',
                'sep.': 'Sep', 'sept.': 'Sep', 'sep': 'Sep', 'sept': 'Sep',
                'oct.': 'Oct', 'oct': 'Oct',
                'nov.': 'Nov', 'nov': 'Nov',
                'dic.': 'Dec', 'dic': 'Dec'
            }
            
            normalized_date = date_string.lower()
            for spanish, english in month_map.items():
                normalized_date = normalized_date.replace(spanish, english)
            
            # Try different date formats
            date_formats = [
                "%b %d, %Y %I:%M %p",  # Jul 13, 2026 6:55 am
                "%b %d, %Y %I:%M%p",   # Jul 13, 2026 6:55am (no space)
                "%B %d, %Y %I:%M %p",  # July 13, 2026 6:55 am
                "%d %b %Y, %H:%M",     # 13 Jul 2026, 18:55
                "%d de %B de %Y",      # 13 de julio de 2026
                "%d/%m/%Y %H:%M",      # 13/07/2026 18:55
            ]
            
            for date_format in date_formats:
                try:
                    return datetime.strptime(normalized_date, date_format)
                except ValueError:
                    continue
            
            # If all formats fail, return None
            return None
        except Exception:
            return None
    
    def _generate_evidence_id(self) -> str:
        """Generate a unique evidence ID."""
        count = self.session.query(EvidenceItem).count()
        return f"EV-{count:05d}"
    
    def _import_followers(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import followers from Instagram HTML file."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all follower links
            follower_links = soup.find_all('a', href=True)
            
            for link in follower_links:
                try:
                    url_text = link.get('href', '')
                    if url_text and 'instagram.com' in url_text:
                        username = url_text.split('/')[-1]
                        
                        # Get the date from the parent div
                        parent_div = link.find_parent('div')
                        date_text = None
                        if parent_div:
                            date_div = parent_div.find_next_sibling('div')
                            if date_div:
                                date_text = date_div.get_text(strip=True)
                                published_at = self._parse_instagram_date(date_text)
                            else:
                                published_at = None
                        else:
                            published_at = None
                        
                        # Create content item for follower with enhanced metadata
                        content_item = ContentItem(
                            account_id=self.account_id,
                            collection_run_id=collection_run_id,
                            content_type="follower",  # Specific type for followers
                            platform_id=username,
                            text=f"Follower: @{username}",
                            url=url_text,
                            published_at=published_at,
                            collected_at=datetime.utcnow(),
                            visibility="public",
                            visibility_level="PRIVATE_EXPORT",  # Followers are private data
                            source_file=file_path.name,
                            is_own_post=False,
                        )
                        
                        if self._add_content_item(content_item, "follower"):
                            items_imported += 1
                except Exception as e:
                    errors += 1
                    print(f"Error importing follower: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading followers file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_following(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import following (accounts user follows) from Instagram HTML file."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all following links
            following_links = soup.find_all('a', href=True)
            
            for link in following_links:
                try:
                    url_text = link.get('href', '')
                    if url_text and 'instagram.com' in url_text:
                        username = url_text.split('/')[-1]
                        
                        # Create content item for following with enhanced metadata
                        content_item = ContentItem(
                            account_id=self.account_id,
                            collection_run_id=collection_run_id,
                            content_type="following",  # Specific type for following
                            platform_id=username,
                            text=f"Following: @{username}",
                            url=url_text,
                            published_at=datetime.utcnow(),
                            collected_at=datetime.utcnow(),
                            visibility="public",
                            visibility_level="PRIVATE_EXPORT",  # Following is private data
                            source_file=file_path.name,
                            is_own_post=False,
                        )
                        
                        if self._add_content_item(content_item, "following"):
                            items_imported += 1
                except Exception as e:
                    errors += 1
                    print(f"Error importing following: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading following file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_close_friends(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import close friends from Instagram HTML file."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all close friend links
            friend_links = soup.find_all('a', href=True)
            
            for link in friend_links:
                try:
                    url_text = link.get('href', '')
                    if url_text and 'instagram.com' in url_text:
                        username = url_text.split('/')[-1]
                        
                        # Create content item for close friend with enhanced metadata
                        content_item = ContentItem(
                            account_id=self.account_id,
                            collection_run_id=collection_run_id,
                            content_type="close_friend",  # Specific type for close friends
                            platform_id=username,
                            text=f"Close Friend: @{username}",
                            url=url_text,
                            published_at=datetime.utcnow(),
                            collected_at=datetime.utcnow(),
                            visibility="public",
                            visibility_level="PRIVATE_EXPORT",  # Close friends are private data
                            source_file=file_path.name,
                            is_own_post=False,
                        )
                        
                        if self._add_content_item(content_item, "close_friend"):
                            items_imported += 1
                except Exception as e:
                    errors += 1
                    print(f"Error importing close friend: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading close friends file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_profile_searches(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import recent profile searches from Instagram HTML file."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all searched profile links
            search_links = soup.find_all('a', href=True)
            
            for link in search_links:
                try:
                    url_text = link.get('href', '')
                    if url_text and 'instagram.com' in url_text:
                        username = url_text.split('/')[-1]
                        
                        # Create content item for profile search
                        content_item = ContentItem(
                            account_id=self.account_id,
                            collection_run_id=collection_run_id,
                            content_type="profile_search",  # Specific type for profile searches
                            platform_id=username,
                            text=f"Profile Search: @{username}",
                            url=url_text,
                            published_at=datetime.utcnow(),
                            collected_at=datetime.utcnow(),
                            visibility="public",
                            visibility_level="PRIVATE_EXPORT",  # Profile searches are private data
                            source_file=file_path.name,
                            is_own_post=False,
                        )
                        
                        if self._add_content_item(content_item, "profile_search"):
                            items_imported += 1
                except Exception as e:
                    errors += 1
                    print(f"Error importing profile search: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading profile searches file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_profile_information(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import profile information from Instagram HTML file."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract profile information
            profile_data = {
                "email": None,
                "phone": None,
                "username": None,
                "full_name": None,
                "bio": None,
                "website": None,
                "gender": None,
                "profile_photo": None
            }
            
            # Find all table rows with profile information
            table_rows = soup.find_all('tr')
            
            for row in table_rows:
                label_cell = row.find('td', class_='_a6_q')
                if label_cell:
                    label_text = label_cell.get_text(strip=True)
                    # The value is in the nested div within the same cell
                    value_div = label_cell.find('div')
                    if value_div:
                        # Get the text from the nested div (skip the label)
                        nested_divs = value_div.find_all('div')
                        if nested_divs:
                            value_text = nested_divs[0].get_text(strip=True)
                        else:
                            value_text = value_div.get_text(strip=True)
                            # Remove the label text if it's included
                            if label_text in value_text:
                                value_text = value_text.replace(label_text, '').strip()
                        
                        if "Correo electrónico" in label_text:
                            profile_data["email"] = value_text
                        elif "Número de teléfono" in label_text:
                            profile_data["phone"] = value_text
                        elif "Nombre de usuario" in label_text:
                            profile_data["username"] = value_text
                        elif "Nombre" in label_text and "Nombre de usuario" not in label_text:
                            profile_data["full_name"] = value_text
                        elif "Presentación" in label_text or "Biografía" in label_text:
                            profile_data["bio"] = value_text
                        elif "Sitio web" in label_text or "Enlace" in label_text:
                            profile_data["website"] = value_text
                        elif "Género" in label_text:
                            profile_data["gender"] = value_text
            
            # Extract profile photo
            profile_photo_div = soup.find('div', string='Foto del perfil')
            if profile_photo_div:
                img = profile_photo_div.find('img')
                if img:
                    profile_data["profile_photo"] = img.get('src', '')
            
            # Create a content item with profile metadata
            profile_text = f"Profile: {profile_data['full_name'] or 'Unknown'} (@{profile_data['username'] or 'unknown'})"
            if profile_data["bio"]:
                profile_text += f" - Bio: {profile_data['bio']}"
            if profile_data["email"]:
                profile_text += f" - Email: {profile_data['email']}"
            if profile_data["phone"]:
                profile_text += f" - Phone: {profile_data['phone']}"
            
            content_item = ContentItem(
                account_id=self.account_id,
                collection_run_id=collection_run_id,
                content_type="profile_metadata",
                platform_id=profile_data["username"],
                text=profile_text,
                url=None,
                published_at=datetime.utcnow(),
                collected_at=datetime.utcnow(),
                visibility="public",
                visibility_level="SECURITY_PRIVATE",  # Profile info is very sensitive
                source_file=file_path.name,
                is_own_post=False,
            )
            
            if self._add_content_item(content_item, "profile_metadata"):
                items_imported += 1
                
        except Exception as e:
            errors += 1
            print(f"Error importing profile information: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_contacts(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import synced contacts from Instagram HTML file."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all contact entries (div with class _a6-g)
            contact_entries = soup.find_all('div', class_='_a6-g')
            
            for entry in contact_entries:
                try:
                    # Extract contact information
                    all_cells = entry.find_all('td', class_='_a6_q')
                    first_name = None
                    last_name = None
                    contact_info = None
                    
                    for cell in all_cells:
                        cell_text = cell.get_text(strip=True)
                        if 'First Name' in cell_text:
                            contact_div = cell.find('div')
                            if contact_div:
                                nested_divs = contact_div.find_all('div')
                                if nested_divs:
                                    first_name = nested_divs[0].get_text(strip=True)
                                else:
                                    first_name = contact_div.get_text(strip=True)
                                    if 'First Name' in first_name:
                                        first_name = first_name.replace('First Name', '').strip()
                        elif 'Last Name' in cell_text:
                            contact_div = cell.find('div')
                            if contact_div:
                                nested_divs = contact_div.find_all('div')
                                if nested_divs:
                                    last_name = nested_divs[0].get_text(strip=True)
                                else:
                                    last_name = contact_div.get_text(strip=True)
                                    if 'Last Name' in last_name:
                                        last_name = last_name.replace('Last Name', '').strip()
                        elif 'Contact Information' in cell_text:
                            contact_div = cell.find('div')
                            if contact_div:
                                nested_divs = contact_div.find_all('div')
                                if nested_divs:
                                    contact_info = nested_divs[0].get_text(strip=True)
                                else:
                                    contact_info = contact_div.get_text(strip=True)
                                    if 'Contact Information' in contact_info:
                                        contact_info = contact_info.replace('Contact Information', '').strip()
                    
                    if not first_name and not contact_info:
                        continue
                    
                    # Create contact text
                    contact_text = f"Contact: {first_name or ''} {last_name or ''}".strip()
                    if contact_info:
                        contact_text += f" - {contact_info}"
                    
                    content_item = ContentItem(
                        account_id=self.account_id,
                        collection_run_id=collection_run_id,
                        content_type="contact",
                        platform_id=contact_info or first_name,
                        text=contact_text,
                        url=None,
                        published_at=datetime.utcnow(),
                        collected_at=datetime.utcnow(),
                        visibility="public",
                        visibility_level="PRIVATE_EXPORT",  # Contacts are private data
                        source_file=file_path.name,
                        is_own_post=False,
                    )
                    
                    if self._add_content_item(content_item, "contact"):
                        items_imported += 1
                        
                except Exception as e:
                    errors += 1
                    print(f"Error importing contact: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading contacts file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
    
    def _import_login_activity(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import login activity with device information from Instagram HTML file."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all login entries (div with class _a6-g)
            login_entries = soup.find_all('div', class_='_a6-g')
            
            for entry in login_entries:
                try:
                    # Extract login information
                    all_cells = entry.find_all('td', class_='_a6_q')
                    user_agent = None
                    ip_address = None
                    login_time = None
                    
                    for cell in all_cells:
                        cell_text = cell.get_text(strip=True)
                        if 'Agente de usuario' in cell_text or 'User Agent' in cell_text:
                            contact_div = cell.find('div')
                            if contact_div:
                                nested_divs = contact_div.find_all('div')
                                if nested_divs:
                                    user_agent = nested_divs[0].get_text(strip=True)
                                else:
                                    user_agent = contact_div.get_text(strip=True)
                                    if 'Agente de usuario' in user_agent:
                                        user_agent = user_agent.replace('Agente de usuario', '').strip()
                                    elif 'User Agent' in user_agent:
                                        user_agent = user_agent.replace('User Agent', '').strip()
                        elif 'Dirección IP' in cell_text or 'IP Address' in cell_text:
                            contact_div = cell.find('div')
                            if contact_div:
                                nested_divs = contact_div.find_all('div')
                                if nested_divs:
                                    ip_address = nested_divs[0].get_text(strip=True)
                                else:
                                    ip_address = contact_div.get_text(strip=True)
                                    if 'Dirección IP' in ip_address:
                                        ip_address = ip_address.replace('Dirección IP', '').strip()
                                    elif 'IP Address' in ip_address:
                                        ip_address = ip_address.replace('IP Address', '').strip()
                    
                    # Extract time from the time cell
                    time_cell = entry.find('td', class_='_a6_q', string=lambda text: text and ('Fecha y hora' in text or 'Date and time' in text))
                    if time_cell:
                        time_value_cell = time_cell.find_next_sibling('td')
                        if time_value_cell:
                            time_text = time_value_cell.get_text(strip=True)
                            login_time = self._parse_instagram_date(time_text)
                    
                    if not user_agent:
                        continue
                    
                    # Parse device information from user agent
                    device_info = self._parse_device_info(user_agent)
                    
                    # Create login activity text with more detailed device info
                    login_text = f"Login from {device_info['device_type']}"
                    if device_info['device_name']:
                        login_text += f" ({device_info['device_name']})"
                    if device_info['os']:
                        login_text += f" - OS: {device_info['os']}"
                    if ip_address:
                        login_text += f" - IP: {ip_address}"
                    
                    # Include full user agent in text for reference
                    if user_agent:
                        login_text += f" - UA: {user_agent[:150]}"
                    
                    content_item = ContentItem(
                        account_id=self.account_id,
                        collection_run_id=collection_run_id,
                        content_type="login_activity",
                        platform_id=ip_address or user_agent[:50],
                        text=login_text,
                        url=None,
                        published_at=login_time,
                        collected_at=datetime.utcnow(),
                        visibility="public",
                        visibility_level="SECURITY_PRIVATE",  # Login activity is very sensitive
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
    
    def _parse_device_info(self, user_agent: str) -> Dict[str, str]:
        """Parse device information from user agent string."""
        device_info = {
            "device_type": "Unknown",
            "device_name": None,
            "os": None,
        }
        
        user_agent_lower = user_agent.lower()
        
        # Detect device type
        if "android" in user_agent_lower:
            device_info["device_type"] = "Android"
            # Try to extract device name and OS version
            if ";" in user_agent:
                parts = user_agent.split(";")
                for part in parts:
                    part_lower = part.lower().strip()
                    if "android" in part_lower:
                        # Extract Android version
                        device_info["os"] = part.strip()
                    # Look for device model (usually between semicolons, not containing common words)
                    # Common Android device patterns: SM- (Samsung), Redmi (Xiaomi), Pixel (Google), TECNO, etc.
                    elif (len(part.strip()) > 3 and len(part.strip()) < 50 and 
                          not any(word in part_lower for word in ["android", "linux", "mobile", "wv", "build", "chrome", "safari", "webkit", "instagram", "barcelona", "dpi", "pt_", "en_", "es_", "320", "720", "1080", "1440", "mt6", "mt8"])):
                        # Check if it looks like a device model (contains letters and numbers, or known brand prefixes)
                        part_stripped = part.strip()
                        if (any(char.isdigit() for char in part_stripped) or 
                            any(prefix in part_lower for prefix in ["sm-", "redmi", "pixel", "moto", "oneplus", "huawei", "honor", "oppo", "vivo", "realme", "tecno", "infinix", "itel", "samsung"])):
                            device_info["device_name"] = part_stripped
                            # If we found a device name, break to avoid overwriting with less specific info
                            break
        elif "iphone" in user_agent_lower or "ipad" in user_agent_lower or "ios" in user_agent_lower:
            device_info["device_type"] = "iOS"
            device_info["os"] = "iOS"
            # Try to extract iOS device model
            if "iphone" in user_agent_lower:
                device_info["device_name"] = "iPhone"
            elif "ipad" in user_agent_lower:
                device_info["device_name"] = "iPad"
        elif "windows" in user_agent_lower:
            device_info["device_type"] = "Windows"
            device_info["os"] = "Windows"
        elif "mac" in user_agent_lower:
            device_info["device_type"] = "Mac"
            device_info["os"] = "macOS"
        elif "linux" in user_agent_lower:
            device_info["device_type"] = "Linux"
            device_info["os"] = "Linux"
        
        return device_info
    
    def _import_own_posts(self, file_path: Path, collection_run_id: int) -> Dict[str, Any]:
        """Import own posts from Instagram HTML file."""
        items_imported = 0
        errors = 0
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all post entries (div with class _a6-g)
            post_entries = soup.find_all('div', class_='_a6-g')
            
            for entry in post_entries:
                try:
                    # Extract caption/text
                    caption_text = ""
                    media_div = entry.find('td', string='Contenido multimedia')
                    if media_div:
                        caption = media_div.find_next_sibling('td')
                        if caption:
                            caption_div = caption.find('div')
                            if caption_div:
                                caption_text = self._normalize_text(caption_div.get_text(strip=True))
                    
                    # Extract tagged users
                    tagged_users = []
                    tagged_div = entry.find('div', string='Usuarios etiquetados')
                    if tagged_div:
                        tagged_text = tagged_div.find_next('div')
                        if tagged_text:
                            tagged_content = tagged_text.get_text(strip=True)
                            # Parse tagged users format: "username (Etiquetado, 0.00, 0.00)"
                            if tagged_content:
                                tagged_users.append(tagged_content.split('(')[0].strip())
                    
                    # Extract device info
                    device_info = None
                    device_div = entry.find('div', string='Identificador del dispositivo')
                    if device_div:
                        device_text = device_div.find_next('div')
                        if device_text:
                            device_info = device_text.get_text(strip=True)
                    
                    # Extract source type
                    source_type = None
                    source_div = entry.find('div', string='Tipo de origen')
                    if source_div:
                        source_text = source_div.find_next('div')
                        if source_text:
                            source_type = source_text.get_text(strip=True)
                    
                    # Extract media file path
                    media_file = None
                    media_div = entry.find('td', string='Contenido multimedia')
                    if media_div:
                        img = media_div.find('img')
                        if img:
                            media_file = img.get('src', '')
                    
                    # Extract mentions from caption text
                    mentioned_users = self._extract_mentions(caption_text)
                    
                    # Create content item for own post
                    content_item = ContentItem(
                        account_id=self.account_id,
                        collection_run_id=collection_run_id,
                        content_type=ContentType.POST.value,
                        platform_id=f"own_post_{items_imported}",  # Generate unique ID
                        text=caption_text,
                        url=None,  # Own posts may not have public URLs
                        published_at=datetime.utcnow(),
                        collected_at=datetime.utcnow(),
                        visibility="public",
                        visibility_level="PUBLIC",  # Own posts are public content
                        tagged_users=json.dumps(tagged_users) if tagged_users else None,
                        mentioned_users=json.dumps(mentioned_users) if mentioned_users else None,
                        media_file_path=media_file,
                        source_file=file_path.name,
                        is_own_post=True,  # This is own content
                    )
                    
                    if self._add_content_item(content_item, ContentType.POST.value):
                        items_imported += 1
                except Exception as e:
                    errors += 1
                    print(f"Error importing own post: {e}")
        
        except Exception as e:
            errors += 1
            print(f"Error reading own posts file: {e}")
        
        return {"items_imported": items_imported, "errors": errors}
