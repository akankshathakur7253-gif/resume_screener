"""
Resume Parser & Skill Matching Engine
Handles PDF extraction, skill matching, and scoring
"""
import re
import pdfplumber
import PyPDF2
from typing import List, Dict, Tuple
from dataclasses import dataclass
from collections import Counter

@dataclass
class ResumeMatchResult:
    candidate_name: str
    matched_skills: List[str]
    unmatched_skills: List[str]
    match_percentage: float
    total_skills: int
    skill_frequency: Dict[str, int]

class ResumeParser:
    def __init__(self):
        self.skill_patterns = {
            "python": ["python", "py"],
            "javascript": ["javascript", "js", "node.js", "nodejs"],
            "typescript": ["typescript", "ts"],
            "java": ["java"],
            "c++": ["c++", "cpp"],
            "c#": ["c#", "csharp", ".net"],
            "go": ["golang", "go lang"],
            "rust": ["rust"],
            "ruby": ["ruby", "rails"],
            "php": ["php"],
            "swift": ["swift"],
            "kotlin": ["kotlin"],
            "scala": ["scala"],
            "r": [" r ", "r programming"],
            "matlab": ["matlab"],
            "react": ["react", "reactjs", "react.js"],
            "angular": ["angular", "angularjs"],
            "vue": ["vue", "vuejs", "vue.js"],
            "django": ["django"],
            "flask": ["flask"],
            "fastapi": ["fastapi", "fast api"],
            "spring": ["spring", "spring boot", "springboot"],
            "html": ["html", "html5"],
            "css": ["css", "css3"],
            "bootstrap": ["bootstrap"],
            "tailwind": ["tailwind", "tailwindcss"],
            "sql": ["sql", "mysql", "postgresql", "sqlite", "oracle"],
            "mongodb": ["mongodb", "mongo"],
            "redis": ["redis"],
            "elasticsearch": ["elasticsearch", "elastic search"],
            "cassandra": ["cassandra"],
            "dynamodb": ["dynamodb", "dynamo db"],
            "aws": ["aws", "amazon web services", "ec2", "s3", "lambda"],
            "azure": ["azure", "microsoft azure"],
            "gcp": ["gcp", "google cloud", "google cloud platform"],
            "docker": ["docker", "containerization"],
            "kubernetes": ["kubernetes", "k8s"],
            "jenkins": ["jenkins"],
            "git": ["git", "github", "gitlab", "bitbucket"],
            "terraform": ["terraform"],
            "ansible": ["ansible"],
            "ci/cd": ["ci/cd", "cicd", "continuous integration", "continuous deployment"],
            "machine learning": ["machine learning", "ml", "scikit-learn", "sklearn"],
            "deep learning": ["deep learning", "neural networks", "cnn", "rnn", "lstm"],
            "tensorflow": ["tensorflow", "tf"],
            "pytorch": ["pytorch", "torch"],
            "pandas": ["pandas"],
            "numpy": ["numpy"],
            "matplotlib": ["matplotlib"],
            "seaborn": ["seaborn"],
            "opencv": ["opencv", "cv2"],
            "nlp": ["nlp", "natural language processing"],
            "computer vision": ["computer vision"],
            "linux": ["linux", "unix", "ubuntu", "centos"],
            "excel": ["excel", "ms excel"],
            "tableau": ["tableau"],
            "powerbi": ["powerbi", "power bi"],
            "jira": ["jira"],
            "agile": ["agile", "scrum", "kanban"],
            "rest api": ["rest", "restful", "api", "apis"],
            "graphql": ["graphql"],
            "microservices": ["microservices", "micro services"],
            "blockchain": ["blockchain", "web3", "solidity"],
        }
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        text = ""
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f"pdfplumber failed: {e}")
        
        if not text.strip():
            try:
                with open(pdf_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    for page in reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as e:
                print(f"PyPDF2 failed: {e}")
        
        return text.lower()
    
    def extract_name(self, text: str) -> str:
        lines = text.strip().split('\n')
        
        for line in lines[:5]:
            line = line.strip()
            if line and len(line) > 2 and len(line) < 50:
                if not re.search(r'[@\d]', line):
                    return line.title()
        
        return "Unknown Candidate"
    
    def find_skills(self, text: str, target_skills: List[str]) -> Tuple[List[str], List[str], Dict[str, int]]:
        matched = []
        unmatched = []
        skill_freq = {}
        
        target_skills = [skill.lower().strip() for skill in target_skills]
        
        for skill in target_skills:
            skill_lower = skill.lower()
            found = False
            count = 0
            
            if skill_lower in text:
                found = True
                count = len(re.findall(r'\b' + re.escape(skill_lower) + r'\b', text))
            
            if not found and skill_lower in self.skill_patterns:
                for pattern in self.skill_patterns[skill_lower]:
                    pattern_count = len(re.findall(r'\b' + re.escape(pattern.lower()) + r'\b', text))
                    if pattern_count > 0:
                        found = True
                        count += pattern_count
            
            if not found and ' ' in skill_lower:
                parts = skill_lower.split()
                if all(part in text for part in parts):
                    found = True
                    count = 1
            
            if found:
                matched.append(skill)
                skill_freq[skill] = count
            else:
                unmatched.append(skill)
        
        return matched, unmatched, skill_freq
    
    def calculate_match_percentage(self, matched: List[str], total: int) -> float:
        if total == 0:
            return 0.0
        return round((len(matched) / total) * 100, 2)
    
    def process_resume(self, pdf_path: str, job_skills: List[str]) -> ResumeMatchResult:
        text = self.extract_text_from_pdf(pdf_path)
        name = self.extract_name(text)
        
        matched, unmatched, freq = self.find_skills(text, job_skills)
        percentage = self.calculate_match_percentage(matched, len(job_skills))
        
        return ResumeMatchResult(
            candidate_name=name,
            matched_skills=matched,
            unmatched_skills=unmatched,
            match_percentage=percentage,
            total_skills=len(job_skills),
            skill_frequency=freq
        )
    
    def process_multiple_resumes(self, pdf_paths: List[str], job_skills: List[str]) -> List[ResumeMatchResult]:
        results = []
        for path in pdf_paths:
            try:
                result = self.process_resume(path, job_skills)
                results.append(result)
            except Exception as e:
                print(f"Error processing {path}: {e}")
        
        results.sort(key=lambda x: x.match_percentage, reverse=True)
        return results
    
    def generate_report_text(self, results: List[ResumeMatchResult], job_title: str = "Job Position") -> str:
        report = []
        report.append("=" * 80)
        report.append("RESUME SCREENING REPORT - " + job_title.upper())
        report.append("Total Candidates: " + str(len(results)))
        report.append("Required Skills: " + str(results[0].total_skills if results else 0))
        report.append("=" * 80)
        report.append("")
        
        for i, result in enumerate(results, 1):
            report.append("-" * 80)
            report.append("RANK #" + str(i) + ": " + result.candidate_name)
            report.append("Match Percentage: " + str(result.match_percentage) + "%")
            report.append("Matched Skills (" + str(len(result.matched_skills)) + "/" + str(result.total_skills) + "):")
            
            for skill in result.matched_skills:
                freq = result.skill_frequency.get(skill, 0)
                if freq > 1:
                    report.append("  + " + skill + " (mentioned " + str(freq) + " times)")
                else:
                    report.append("  + " + skill)
            
            report.append("")
            report.append("Unmatched Skills (" + str(len(result.unmatched_skills)) + "):")
            for skill in result.unmatched_skills:
                report.append("  - " + skill)
            
            report.append("")
        
        report.append("=" * 80)
        report.append("END OF REPORT")
        report.append("=" * 80)
        
        return "\n".join(report)