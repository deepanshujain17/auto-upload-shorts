from datetime import datetime, timezone, timedelta
import html
import os
from settings import HTMLSettings
from settings.presentation import LandscapeCard

# --- GENERATE HTML ---
def create_html_card(article, output_path="temp.html"):
    """
    Creates an HTML card from the given article data.

    Args:
        article (dict): Article data containing title, description, etc.
        output_path (str): Path where the HTML file will be saved

    Raises:
        ValueError: If article data is invalid
        IOError: If there's an error writing the file
    """
    try:
        # Pre-calculate all article-related variables
        title = article.get("title", "No Title")
        description = article.get("description", "No Description")
        image_url = article.get("image", "")
        published_at = article.get("publishedAt")
        source = article.get('source', {}).get('name', 'Unknown')

        # Source of the article
        print(f"🌐 News Source: {source}")

        # Process image HTML
        image_html = f"<img src='{image_url}' alt='News image'>" if image_url else ""

        # Process publish date to IST
        published = "Unknown"
        if published_at:
            try:
                # Parse as UTC-aware datetime
                dt = datetime.strptime(published_at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)

                # Convert to IST (UTC+5:30)
                ist = timezone(timedelta(hours=5, minutes=30))
                ist_time = dt.astimezone(ist)

                # Format as readable IST time
                published = ist_time.strftime("%Y-%m-%d %H:%M")
            except ValueError as e:
                print(f"Error parsing date: {str(e)}")

        html_template = """
        <html>
          <head>
            <style>
              body {{
                font-family: {font_family};
                background-color: #f9f9f9;
                margin: 0;
                padding: 0px;
                display: flex;
                justify-content: center;
              }}
        
              .card {{
                width: {width}px;
                background-color: white;
                border-radius: {border_radius}px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
                overflow: hidden;
              }}
        
              .card img {{
                width: 100%;
                height: auto;
                display: block;
              }}
        
              .card-content {{
                padding: 16px;
              }}
        
              .card-content h2 {{
                font-size: {title_size}px;
                margin-top: {title_margin}px;
                margin-bottom: 8px;
              }}
        
              .card-content p {{
                font-size: {desc_size}px;
                margin: 8px 0;
              }}
        
              .card-content .meta {{
                font-size: {meta_size}px;
                color: gray;
                margin-top: 12px;
              }}
            </style>
          </head>
          <body>
            <div class="card">
              {image_html}
              <div class="card-content">
                <h2>{title}</h2>
                <p>{description}</p>
                <div class="meta">
                  <p>
                    <b>Source:</b> {source}&emsp; | &emsp;<b>Published:</b> {published}
                  </p>
                </div>
              </div>
            </div>
          </body>
        </html>
        """

        html_content = html_template.format(
            width=HTMLSettings.CARD_WIDTH,
            border_radius=HTMLSettings.BORDER_RADIUS,
            title_size=HTMLSettings.TITLE_FONT_SIZE,
            title_margin=HTMLSettings.TITLE_MARGIN_TOP,
            desc_size=HTMLSettings.DESCRIPTION_FONT_SIZE,
            meta_size=HTMLSettings.META_FONT_SIZE,
            font_family=HTMLSettings.FONT_FAMILY,
            title=title,
            description=description,
            image_html=image_html,
            source=source,
            published=published
        )

        # Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Write the HTML file
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(html_content)
        except IOError as e:
            print(f"Error writing HTML file: {str(e)}")
            raise

    except KeyError as e:
        print(f"Missing required article data: {str(e)}")
        raise ValueError(f"Invalid article data: {str(e)}")
    except Exception as e:
        print(f"Unexpected error creating HTML card: {str(e)}")
        raise


def _esc(value) -> str:
    """Escape text for HTML. str.format does not rescan these values."""
    return html.escape(str(value))


def _published_ist(published_at):
    """Format a UTC publishedAt stamp as IST, matching the Short card clock."""
    if not published_at:
        return "Unknown"
    try:
        dt = datetime.strptime(published_at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        ist = timezone(timedelta(hours=5, minutes=30))
        return dt.astimezone(ist).strftime("%Y-%m-%d %H:%M")
    except ValueError as e:
        print(f"Error parsing date: {str(e)}")
        return "Unknown"


def create_landscape_html_card(article: dict, output_path: str) -> None:
    """Write a fixed-size landscape news card. Does not change the Short card."""
    title = _esc(article.get("title", "No Title"))
    description = _esc(article.get("description", "No Description"))
    source = _esc(article.get("source", {}).get("name", "Unknown"))
    image_url = article.get("image", "") or ""
    published = _published_ist(article.get("publishedAt"))

    print(f"🌐 News Source: {article.get('source', {}).get('name', 'Unknown')}")

    if image_url:
        image_html = f"<img src='{_esc(image_url)}' alt='News image'>"
    else:
        image_html = ""

    html_template = """
    <html>
      <head>
        <style>
          body {{
            font-family: {font_family};
            background-color: #f9f9f9;
            margin: 0;
            padding: 0;
          }}

          .card {{
            width: {card_width}px;
            height: {card_height}px;
            box-sizing: border-box;
            padding: {card_padding}px;
            border-radius: {card_radius}px;
            overflow: hidden;
            background-color: white;
            display: flex;
            flex-direction: row;
            gap: {image_gap}px;
          }}

          .image-well {{
            width: {image_width}px;
            height: {image_height}px;
            flex: 0 0 {image_width}px;
            border-radius: {image_radius}px;
            overflow: hidden;
            background: {placeholder};
          }}

          .image-well img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
          }}

          .text-col {{
            display: flex;
            flex-direction: column;
            justify-content: center;
            flex: 1;
            min-width: 0;
            overflow: hidden;
          }}

          .card-title {{
            font-size: {title_size}px;
            font-weight: {title_weight};
            line-height: {title_line_height};
            color: {title_color};
            margin: 0;
            display: -webkit-box;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: {title_lines};
            line-clamp: {title_lines};
            overflow: hidden;
            overflow-wrap: break-word;
          }}

          .card-desc {{
            font-size: {desc_size}px;
            color: {desc_color};
            line-height: {desc_line_height};
            margin: 20px 0 0;
            display: -webkit-box;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: {desc_lines};
            line-clamp: {desc_lines};
            overflow: hidden;
            overflow-wrap: break-word;
          }}

          .meta {{
            margin-top: 28px;
            font-size: {meta_size}px;
            color: {meta_color};
          }}

          .meta p {{
            margin: 0;
          }}

          .meta .label {{
            font-weight: 700;
          }}
        </style>
      </head>
      <body>
        <div class="card">
          <div class="image-well">
            {image_html}
          </div>
          <div class="text-col">
            <h2 class="card-title">{title}</h2>
            <p class="card-desc">{description}</p>
            <div class="meta">
              <p>
                <span class="label">Source:</span> {source}&emsp; | &emsp;<span class="label">Published:</span> {published}
              </p>
            </div>
          </div>
        </div>
      </body>
    </html>
    """

    html_content = html_template.format(
        font_family=HTMLSettings.FONT_FAMILY,
        card_width=LandscapeCard.CARD_WIDTH,
        card_height=LandscapeCard.CARD_HEIGHT,
        card_padding=LandscapeCard.CARD_PADDING,
        card_radius=LandscapeCard.CARD_RADIUS,
        image_gap=LandscapeCard.IMAGE_GAP,
        image_width=LandscapeCard.IMAGE_WIDTH,
        image_height=LandscapeCard.IMAGE_HEIGHT,
        image_radius=LandscapeCard.IMAGE_RADIUS,
        placeholder=LandscapeCard.PLACEHOLDER,
        title_size=LandscapeCard.TITLE_SIZE,
        title_weight=LandscapeCard.TITLE_WEIGHT,
        title_line_height=LandscapeCard.TITLE_LINE_HEIGHT,
        title_color=LandscapeCard.TITLE_COLOR,
        title_lines=LandscapeCard.TITLE_LINES,
        desc_size=LandscapeCard.DESC_SIZE,
        desc_color=LandscapeCard.DESC_COLOR,
        desc_line_height=LandscapeCard.DESC_LINE_HEIGHT,
        desc_lines=LandscapeCard.DESC_LINES,
        meta_size=LandscapeCard.META_SIZE,
        meta_color=LandscapeCard.META_COLOR,
        image_html=image_html,
        title=title,
        description=description,
        source=source,
        published=published,
    )

    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
