# RenderCV YAML Schema Reference

## Basic Structure

```yaml
cv:
  name: "Full Name"
  location: "City, State"  # Optional
  email: email@example.com
  phone: "+1 xxx xxx xxxx"
  website: https://example.com  # Optional
  social_networks:
    - network: LinkedIn  # GitHub, Orcid, Mastodon, etc.
      username: your-username
  sections:
    # See section types below
```

---

## Section Types

### Summary (text entries)
```yaml
summary:
  - "Paragraph of text describing yourself."
```

### Experience
```yaml
experience:
  - company: Company Name
    position: Job Title
    start_date: 2024-01
    end_date: 2024-12  # or "present"
    location: City, State
    highlights:
      - "Achievement or responsibility"
```

### Projects
```yaml
projects:
  - name: "[Project Name](https://github.com/link)"
    start_date: 2024-01
    end_date: 2024-12
    highlights:
      - "What you built or accomplished"
```

### Education
```yaml
education:
  - institution: University Name
    area: Field of Study
    degree: "Master's"
    grade: "GPA: 3.80/4"
    start_date: 2024-09
    end_date: 2025-12
    location: City, State
```

### Skills (one-line entries)
```yaml
skills:
  - label: Category Name
    details: Skill1, Skill2, Skill3
```

### Publications
```yaml
publications:
  - title: Publication Title
    authors: []  # List of author names
    journal: Journal Name
    date: 2024-01
    summary: Brief description
```

### Certifications (bullet entries)
```yaml
certifications:
  - bullet: "Certification Name: Details"
```

---

## Design Settings

```yaml
design:
  theme: sb2nov  # or classic, moderncv, engineeringresumes
  
  page:
    size: a4  # or letterpaper
    top_margin: 1cm
    bottom_margin: 1cm
    left_margin: 1cm
    right_margin: 1cm
    show_page_numbering: false
    show_last_updated_date: false
  
  text:
    font_family: Times New Roman
    font_size: 9pt
    leading: 0.5em  # Line spacing
    alignment: justified
  
  header:
    name_font_size: 20pt
    name_bold: true
    use_icons_for_connections: true
    alignment: center
  
  section_titles:
    font_size: 1.1em
    bold: true
    vertical_space_above: 0.25cm
    vertical_space_below: 0.15cm
  
  entries:
    vertical_space_between_entries: 0.6em
    date_and_location_width: 3.8cm
  
  highlights:
    bullet: "•"
    vertical_space_between_highlights: 0.1cm
```

---

## Entry Templates (Customize Display)

```yaml
  entry_types:
    education_entry:
      main_column_first_row_template: |-
        **INSTITUTION**
        *DEGREE in AREA* (GRADE)
    
    experience_entry:
      main_column_first_row_template: |-
        **POSITION**
        *COMPANY*
    
    publication_entry:
      main_column_first_row_template: '**TITLE**'
      main_column_second_row_without_url_template: |-
        AUTHORS
        JOURNAL
```

**Placeholders**: `NAME`, `INSTITUTION`, `DEGREE`, `AREA`, `GRADE`, `POSITION`, `COMPANY`, `TITLE`, `AUTHORS`, `JOURNAL`, `DATE`, `LOCATION`, `SUMMARY`, `HIGHLIGHTS`, `URL`

---

## Locale Settings

```yaml
locale:
  language: en
  phone_number_format: national
  date_template: MONTH_ABBREVIATION YEAR
  present: present
```

---

## Quick Tips

1. **Dates**: Use `YYYY-MM` format (e.g., `2024-09`)
2. **Links**: Use markdown `[text](url)` in name/title fields
3. **Special chars**: Quote strings with `:` or `<` characters
4. **Empty fields**: Use `field:` or `field: []` for empty lists
