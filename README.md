# Public Perceptions of Generative AI in Anime Production

## Overview
This project analyzes online audience responses to the generative AI controversy surrounding *Ascendance of a Bookworm: Adopted Daughter of an Archduke*.

The study uses YouTube comments to examine sentiment, recurring themes, and observable audience-response patterns through VADER sentiment analysis, manual validation, TF-IDF/NMF topic modeling, qualitative theme interpretation, and engagement analysis.

## Research Questions
**RQ1.** What are the dominant sentiments expressed across online discussions about the use of generative AI in *Ascendance of a Bookworm*?

**RQ2.** What themes and concerns are most frequently expressed in these online discussions?

**RQ3.** What does the observed online audience response suggest about the perceived role and acceptable use of generative AI in anime production?

## Dataset
The final analysis contains **5,379 publicly available YouTube comments** from six selected videos.

The dataset includes comment text, timestamps, likes, and video-level metadata. Because the data come from selected YouTube discussions, the findings represent online digital discourse rather than a representative sample of the general population.

## Methodology

### 1. Data Cleaning
The dataset was checked for structural artifacts, missing values, empty comments, duplicates, whitespace inconsistencies, and timestamp consistency.

### 2. Sentiment Analysis
VADER was used as a baseline sentiment classifier. A stratified sample of **200 comments** was manually annotated for validation.

Validation:
- Accuracy: **67.0%**
- Cohen's Kappa: **0.501**

Sentiment labels should therefore be interpreted as baseline emotional-polarity estimates rather than definitive audience stances.

### 3. Thematic Analysis
After filtering comments with fewer than three informative tokens, **4,924 comments** were analyzed.

Pipeline:

`Text preprocessing → TF-IDF → NMF (6 topics) → qualitative interpretation → 5 themes`

Final themes:
1. Creative Labor and Employment
2. AI as a Production Tool
3. Ethical Boundaries and AI Normalization
4. Anime Identity and Audience Attachment
5. Output Quality and Viewer Priorities

### 4. Audience Response
Audience response was examined through comment volume, likes, highly engaged comments, sentiment, and video visibility.

Comments receiving **≥100 likes** were treated as an exploratory indicator of high engagement, not as direct evidence of agreement.

The selected videos were also grouped into three contextual phases:
1. Initial Controversy
2. Studio Response and Correction
3. Extended Discussion and Aftermath

These phases describe video context and should not be interpreted as causal measurements of changes in public opinion.

## Key Findings

### Sentiment
- Positive: **44.45%**
- Negative: **37.37%**
- Neutral: **18.18%**

### Themes
**Creative Labor and Employment** was the dominant theme at **48.66%** of the thematic dataset.

### Audience Response
- **89.4%** of comments received zero likes.
- Only **28 comments** received at least 100 likes.
- The initial controversy context accounted for **94.89%** of collected comments.
- Highly engaged rate increased from **0.41%** in Phase 1 to **3.68%** in Phase 3.

Overall, the findings suggest that audience perceptions of GenAI are **context-dependent**, particularly in relation to human creative labor, ethical boundaries, production utility, and final output quality.

## Project Structure

```text
.
├── dataset/
├── downloaded_files/
├── .env
├── youtube_scraper_app.py
├── notebook.ipynb
├── notebook.html
├── notebook.pdf
├── figure_3a_theme_distribution.png
├── figure_3b_theme_sentiment.png
├── figure_4a_comment_volume_phase.png
└── figure_4b_high_engagement_phase.png
```

## Installation

Create a virtual environment:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root:

```env
YOUTUBE_API_KEY=your_youtube_api_key
```

Never commit `.env` or expose API credentials.

## Running the Analysis

Open the notebook:

```bash
jupyter notebook notebook.ipynb
```

Run the workflow from data cleaning through sentiment analysis, validation, thematic analysis, audience response analysis, and integrated findings.

## Interpretation Note

A positive sentiment label does **not** necessarily mean that a commenter supports generative AI. Sentiment reflects emotional polarity, while stance toward AI can be more nuanced. For this reason, sentiment is interpreted together with themes and audience-response patterns.

## Author
Research project on public perceptions of generative AI in anime production.
