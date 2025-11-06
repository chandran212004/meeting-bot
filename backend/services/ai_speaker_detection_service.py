import os
import logging
from typing import List, Dict, Any
import re
from groq import Groq
from config import settings

logger = logging.getLogger(__name__)

class AISpeakerDetectionService:
    """
    AI-based speaker detection that analyzes transcript content
    to identify speakers and their names from the conversation
    """
    
    def __init__(self):
        self.groq_client = Groq(api_key=settings.groq_api_key)
        self.model = "llama-3.1-8b-instant"
    
    def detect_speakers_from_transcript(self, transcript_text: str, whisper_segments: List[Dict]) -> Dict[str, Any]:
        """
        Use AI to analyze transcript and detect speakers with their names
        """
        try:
            logger.info("Starting AI-based speaker detection from transcript...")
            
            # Step 1: Analyze transcript for speaker patterns and names
            speaker_analysis = self._analyze_transcript_for_speakers(transcript_text)
            
            # Step 2: Assign speakers to segments based on AI analysis
            speaker_segments = self._assign_speakers_to_segments(
                whisper_segments, 
                speaker_analysis
            )
            
            # Step 3: Validate and refine speaker assignments
            final_segments = self._refine_speaker_assignments(speaker_segments, speaker_analysis)
            
            # Count unique speakers
            unique_speakers = set(seg.get("speaker", "Speaker_1") for seg in final_segments)
            num_speakers = len(unique_speakers)
            
            result = {
                "num_speakers": num_speakers,
                "speaker_segments": final_segments,
                "detected_names": speaker_analysis.get("detected_names", []),
                "speaker_mapping": speaker_analysis.get("speaker_mapping", {})
            }
            
            logger.info(f"AI speaker detection completed: {num_speakers} speakers detected")
            if speaker_analysis.get("detected_names"):
                logger.info(f"Detected names: {speaker_analysis['detected_names']}")
            
            return result
            
        except Exception as e:
            logger.error(f"AI speaker detection failed: {e}")
            # Fallback to single speaker
            return {
                "num_speakers": 1,
                "speaker_segments": [{
                    "speaker": "Speaker_1",
                    "text": transcript_text,
                    "start": 0.0,
                    "end": 60.0
                }],
                "detected_names": [],
                "speaker_mapping": {}
            }
    
    def _analyze_transcript_for_speakers(self, transcript_text: str) -> Dict[str, Any]:
        """
        Use AI to analyze transcript for speaker patterns and names
        """
        try:
            prompt = f"""
            You are a senior executive assistant and meeting analyst with 20+ years of experience in corporate communications. 
            Analyze this business meeting transcript with the precision and insight of a Fortune 500 CEO's chief of staff.

            Meeting Transcript:
            {transcript_text}

            EXECUTIVE ANALYSIS REQUIREMENTS:
            
            1. **Speaker Identification Protocol:**
               - If clear names are mentioned (introductions, direct address), use those names
               - If names are unclear or not mentioned, assign professional titles based on conversation dynamics:
                 * "Meeting Manager" - person leading/organizing the discussion
                 * "Participant" - active contributor to the discussion  
                 * "Client" - external party being served
                 * "Team Lead" - person giving updates or reports
                 * "Stakeholder" - decision maker or authority figure
               
            2. **Professional Context Analysis:**
               - Identify the meeting type (status update, client call, planning session, etc.)
               - Determine speaker roles based on conversation leadership and content
               - Assess formality level and business context
               
            3. **Speaker Change Detection:**
               - Analyze conversation flow and natural turn-taking
               - Identify question-answer patterns
               - Detect topic transitions and speaking style changes
               - Consider pause patterns and conversational cues

            4. **Quality Standards:**
               - Maintain professional naming conventions
               - Ensure speaker assignments make business sense
               - Avoid generic or unclear speaker labels
               - Prioritize clarity and executive-level presentation

            Provide your analysis in this JSON format:
            {{
                "estimated_speakers": 1-4,
                "detected_names": ["Actual Name 1", "Actual Name 2"],
                "professional_titles": ["Meeting Manager", "Participant"],
                "meeting_context": "Brief description of meeting type and purpose",
                "speaker_roles": [
                    {{"speaker": "Speaker_1", "role": "Meeting Manager", "rationale": "Leading discussion and asking questions"}},
                    {{"speaker": "Speaker_2", "role": "Participant", "rationale": "Providing updates and responses"}}
                ],
                "conversation_patterns": [
                    {{"pattern": "leadership_questions", "indicates_speaker_change": true, "text_snippet": "example"}},
                    {{"pattern": "status_updates", "indicates_speaker_change": true, "text_snippet": "example"}}
                ],
                "confidence_level": 0.9,
                "executive_summary": "Professional assessment of the meeting dynamics and speaker identification quality"
            }}
            """
            
            response = self.groq_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert in conversation analysis and speaker identification. Analyze transcripts to identify different speakers and their characteristics."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1000
            )
            
            # Parse AI response
            ai_response = response.choices[0].message.content.strip()
            
            # Try to extract JSON from response
            import json
            try:
                # Find JSON in the response
                json_start = ai_response.find('{')
                json_end = ai_response.rfind('}') + 1
                if json_start >= 0 and json_end > json_start:
                    json_str = ai_response[json_start:json_end]
                    analysis = json.loads(json_str)
                else:
                    raise ValueError("No JSON found in response")
            except:
                # Fallback parsing
                analysis = self._fallback_parse_analysis(ai_response)
            
            # Create professional speaker mapping
            detected_names = analysis.get("detected_names", [])
            professional_titles = analysis.get("professional_titles", [])
            speaker_roles = analysis.get("speaker_roles", [])
            speaker_mapping = {}
            
            # Priority: Use actual names if clearly detected
            if detected_names and len(detected_names) > 0:
                for i, name in enumerate(detected_names[:4]):  # Max 4 speakers
                    if name and name.strip() and len(name.strip()) > 1:
                        speaker_mapping[f"Speaker_{i+1}"] = name.strip()
            
            # Fallback: Use professional titles from role analysis
            if not speaker_mapping and speaker_roles:
                for role_info in speaker_roles[:4]:
                    speaker_id = role_info.get("speaker", "")
                    role_title = role_info.get("role", "")
                    if speaker_id and role_title:
                        speaker_mapping[speaker_id] = role_title
            
            # Final fallback: Use professional titles list
            if not speaker_mapping and professional_titles:
                for i, title in enumerate(professional_titles[:4]):
                    if title and title.strip():
                        speaker_mapping[f"Speaker_{i+1}"] = title.strip()
            
            analysis["speaker_mapping"] = speaker_mapping
            
            logger.info(f"AI analysis completed: {analysis.get('estimated_speakers', 1)} speakers, names: {detected_names}")
            
            return analysis
            
        except Exception as e:
            logger.error(f"AI transcript analysis failed: {e}")
            return {
                "estimated_speakers": 1,
                "detected_names": [],
                "conversation_patterns": [],
                "speaker_change_indicators": [],
                "analysis_confidence": 0.5,
                "speaker_mapping": {}
            }
    
    def _fallback_parse_analysis(self, ai_response: str) -> Dict[str, Any]:
        """
        Fallback parsing when JSON extraction fails
        """
        try:
            # Extract names using regex
            names = []
            name_patterns = [
                r"Hi,?\s+I'?m\s+([A-Z][a-z]+)",
                r"My name is\s+([A-Z][a-z]+)",
                r"This is\s+([A-Z][a-z]+)",
                r"I'm\s+([A-Z][a-z]+)",
                r"([A-Z][a-z]+)\s+here",
                r"Hello\s+([A-Z][a-z]+)",
                r"Hi\s+([A-Z][a-z]+)"
            ]
            
            for pattern in name_patterns:
                matches = re.findall(pattern, ai_response, re.IGNORECASE)
                names.extend(matches)
            
            # Remove duplicates and common words
            common_words = {"sir", "mam", "okay", "cool", "yeah", "here", "there", "what", "how", "when"}
            names = list(set([name.title() for name in names if name.lower() not in common_words]))
            
            # Estimate speakers based on conversation length and patterns
            estimated_speakers = 2 if len(ai_response) > 100 and any(word in ai_response.lower() for word in ["hi", "hello", "yeah", "okay", "cool"]) else 1
            
            # Determine professional titles based on conversation context
            professional_titles = []
            if "manager" in ai_response.lower() or "lead" in ai_response.lower():
                professional_titles = ["Meeting Manager", "Team Member"]
            elif "client" in ai_response.lower() or "customer" in ai_response.lower():
                professional_titles = ["Account Manager", "Client"]
            elif estimated_speakers >= 2:
                professional_titles = ["Meeting Manager", "Participant"]
            else:
                professional_titles = ["Speaker"]
            
            return {
                "estimated_speakers": min(estimated_speakers, max(2, len(names))),
                "detected_names": names[:4],
                "professional_titles": professional_titles[:4],
                "conversation_patterns": [],
                "speaker_change_indicators": [],
                "analysis_confidence": 0.6,
                "speaker_mapping": {}
            }
            
        except Exception as e:
            logger.error(f"Fallback parsing failed: {e}")
            return {
                "estimated_speakers": 1,
                "detected_names": [],
                "conversation_patterns": [],
                "speaker_change_indicators": [],
                "analysis_confidence": 0.3,
                "speaker_mapping": {}
            }
    
    def _assign_speakers_to_segments(self, whisper_segments: List[Dict], speaker_analysis: Dict) -> List[Dict]:
        """
        Assign speakers to Whisper segments based on AI analysis
        """
        try:
            estimated_speakers = speaker_analysis.get("estimated_speakers", 1)
            detected_names = speaker_analysis.get("detected_names", [])
            speaker_mapping = speaker_analysis.get("speaker_mapping", {})
            
            if estimated_speakers == 1:
                # Single speaker - use name if detected, otherwise Speaker_1
                speaker_name = detected_names[0] if detected_names else "Speaker_1"
                return [{
                    "speaker": speaker_name,
                    "text": seg.get("text", "").strip(),
                    "start": seg.get("start", 0),
                    "end": seg.get("end", 0)
                } for seg in whisper_segments if seg.get("text", "").strip()]
            
            # Multiple speakers - analyze conversation patterns
            speaker_segments = []
            current_speaker = "Speaker_1"
            
            for i, segment in enumerate(whisper_segments):
                text = segment.get("text", "").strip()
                if not text:
                    continue
                
                # Check for speaker change indicators
                should_change_speaker = False
                
                if i > 0:
                    prev_text = whisper_segments[i-1].get("text", "").strip().lower()
                    current_text = text.lower()
                    
                    # Conversation patterns that indicate speaker change
                    speaker_change_patterns = [
                        # Question-answer patterns
                        (prev_text.endswith('?') and any(word in current_text for word in ['yes', 'no', 'yeah', 'okay', 'sure', 'right'])),
                        # Greeting responses
                        (any(word in prev_text for word in ['hi', 'hello', 'hey']) and any(word in current_text for word in ['hi', 'hello', 'hey', 'yeah'])),
                        # Turn-taking phrases
                        (any(phrase in current_text for phrase in ['yeah', 'okay', 'cool', 'right', 'sure', 'i see', 'got it'])),
                        # Direct address
                        (any(name.lower() in current_text for name in detected_names)),
                    ]
                    
                    if any(speaker_change_patterns):
                        should_change_speaker = True
                
                # Change speaker if indicated
                if should_change_speaker:
                    if current_speaker == "Speaker_1":
                        current_speaker = "Speaker_2"
                    else:
                        current_speaker = "Speaker_1"
                
                # Use professional speaker mapping (names or titles)
                final_speaker = current_speaker
                if speaker_mapping.get(current_speaker):
                    final_speaker = speaker_mapping[current_speaker]
                elif detected_names:
                    if current_speaker == "Speaker_1" and len(detected_names) > 0:
                        final_speaker = detected_names[0]
                    elif current_speaker == "Speaker_2" and len(detected_names) > 1:
                        final_speaker = detected_names[1]
                else:
                    # Use professional titles as fallback
                    professional_titles = speaker_analysis.get("professional_titles", [])
                    if professional_titles:
                        if current_speaker == "Speaker_1" and len(professional_titles) > 0:
                            final_speaker = professional_titles[0]
                        elif current_speaker == "Speaker_2" and len(professional_titles) > 1:
                            final_speaker = professional_titles[1]
                
                speaker_segments.append({
                    "speaker": final_speaker,
                    "text": text,
                    "start": segment.get("start", 0),
                    "end": segment.get("end", 0)
                })
            
            return speaker_segments
            
        except Exception as e:
            logger.error(f"Speaker assignment failed: {e}")
            return [{
                "speaker": "Speaker_1",
                "text": " ".join([seg.get("text", "") for seg in whisper_segments]),
                "start": 0.0,
                "end": 60.0
            }]
    
    def _refine_speaker_assignments(self, speaker_segments: List[Dict], speaker_analysis: Dict) -> List[Dict]:
        """
        Refine speaker assignments based on conversation flow
        """
        try:
            if len(speaker_segments) <= 1:
                return speaker_segments
            
            # Merge very short segments with neighbors
            refined_segments = []
            
            for i, segment in enumerate(speaker_segments):
                text = segment.get("text", "").strip()
                if not text:
                    continue
                
                # If segment is very short (< 3 words), consider merging
                if len(text.split()) < 3 and i > 0:
                    # Check if it's a simple response that should be merged
                    simple_responses = ['yeah', 'okay', 'yes', 'no', 'right', 'sure', 'cool', 'hi', 'hello']
                    if any(word in text.lower() for word in simple_responses):
                        # Keep as separate speaker (likely a response)
                        refined_segments.append(segment)
                    else:
                        # Merge with previous segment if same speaker
                        if (refined_segments and 
                            refined_segments[-1]["speaker"] == segment["speaker"]):
                            refined_segments[-1]["text"] += " " + text
                            refined_segments[-1]["end"] = segment["end"]
                        else:
                            refined_segments.append(segment)
                else:
                    refined_segments.append(segment)
            
            return refined_segments
            
        except Exception as e:
            logger.error(f"Speaker refinement failed: {e}")
            return speaker_segments

# Singleton instance
ai_speaker_detection_service = AISpeakerDetectionService()
