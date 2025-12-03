"""
Example: How to access the semantic library and integrate with text partitioning

This script demonstrates:
1. Loading semantic data from JSON files
2. Looking up semantic attributes for words
3. Handling missing words (ticket system)
4. Formatting output for text partitioning API
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any

# Paths
DATA_DIR = Path(__file__).parent.parent / "data"
SEMANTIC_ATTR_FILE = DATA_DIR / "semantic_attributes.json"
VISUAL_FEATURES_FILE = DATA_DIR / "visual_features.json"
TICKET_FILE = Path(__file__).parent.parent / "tickets" / "generation_queue.json"

class SemanticLibrary:
    """Manages semantic attribute lookups and missing word tracking."""
    
    def __init__(self):
        """Load semantic data from JSON files."""
        self.semantic_attributes = self._load_json(SEMANTIC_ATTR_FILE)
        self.visual_features = self._load_json(VISUAL_FEATURES_FILE)
        self.ticket_dir = TICKET_FILE.parent
        self.ticket_dir.mkdir(exist_ok=True)
    
    def _load_json(self, filepath: Path) -> Dict[str, List[str]]:
        """Load JSON file, return empty dict if not found."""
        if filepath.exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def get_semantic_attributes(self, word: str) -> Optional[List[str]]:
        """Get semantic attributes for a word. Returns None if not found."""
        word_lower = word.lower().strip()
        return self.semantic_attributes.get(word_lower)
    
    def get_visual_features(self, word: str) -> Optional[List[str]]:
        """Get visual features for a word. Returns None if not found."""
        word_lower = word.lower().strip()
        return self.visual_features.get(word_lower)
    
    def add_to_ticket_queue(self, word: str):
        """Add word to generation queue if not in library."""
        word_lower = word.lower().strip()
        
        # Load existing tickets
        if TICKET_FILE.exists():
            with open(TICKET_FILE, 'r', encoding='utf-8') as f:
                tickets = json.load(f)
        else:
            tickets = {"pending_generation": [], "last_updated": None}
        
        # Add if not already in queue
        if word_lower not in tickets["pending_generation"]:
            tickets["pending_generation"].append(word_lower)
            from datetime import datetime
            tickets["last_updated"] = datetime.now().isoformat()
            
            with open(TICKET_FILE, 'w', encoding='utf-8') as f:
                json.dump(tickets, f, indent=2)
            print(f"Added '{word_lower}' to generation queue")
    
    def get_word_data(self, word: str) -> Dict[str, Any]:
        """Get all available semantic data for a word."""
        word_lower = word.lower().strip()
        
        semantic_attrs = self.get_semantic_attributes(word_lower)
        visual_feats = self.get_visual_features(word_lower)
        
        # If word not found, add to ticket queue
        if semantic_attrs is None and visual_feats is None:
            self.add_to_ticket_queue(word_lower)
        
        return {
            "word": word_lower,
            "semantic_attributes": semantic_attrs,
            "visual_features": visual_feats,
            "concreteness": None,  # TODO: Load from concreteness_scores.txt
            "frequency": None,     # TODO: Load from word_frequency data
        }


def format_partition_output(sentence: str, partitions: List[List[str]], 
                           library: SemanticLibrary) -> Dict[str, Any]:
    """
    Format text partitioning output with semantic data.
    
    Args:
        sentence: Original sentence
        partitions: List of word lists, each representing a partition
        library: SemanticLibrary instance
    
    Returns:
        JSON-ready dictionary with semantic data for each word
    """
    formatted_partitions = []
    
    for partition in partitions:
        words_data = []
        for word in partition:
            word_data = library.get_word_data(word)
            words_data.append(word_data)
        
        formatted_partitions.append({
            "span": partition,
            "words": words_data
        })
    
    return {
        "sentence": sentence,
        "partitions": formatted_partitions
    }


# Example usage
if __name__ == "__main__":
    # Initialize library
    library = SemanticLibrary()
    
    # Example sentence and partitions
    sentence = "the cat sat on the mat"
    partitions = [
        ["the", "cat"],
        ["sat"],
        ["on"],
        ["the", "mat"]
    ]
    
    # Format output with semantic data
    output = format_partition_output(sentence, partitions, library)
    
    # Print formatted JSON
    print(json.dumps(output, indent=2))
    
    # Example: Check individual word
    print("\n" + "="*50)
    print("Individual word lookup example:")
    print("="*50)
    cat_data = library.get_word_data("cat")
    print(json.dumps(cat_data, indent=2))
    
    # Example: Missing word (will be added to ticket queue)
    print("\n" + "="*50)
    print("Missing word example:")
    print("="*50)
    missing_data = library.get_word_data("xylophone")
    print(json.dumps(missing_data, indent=2))

