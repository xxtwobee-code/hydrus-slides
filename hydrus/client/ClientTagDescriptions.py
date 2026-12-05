"""
Personal edit: short descriptions you write for individual tags, to explain what a tag means or does.

They are stored in the client options as one JSON string, { tag : description }, so they live in the normal client database and need no new tables.
Keys are the tags exactly as Hydrus cleans them (lowercase etc.).
"""

import json

from hydrus.core import HydrusTags

from hydrus.client import ClientGlobals as CG

OPTION_NAME = 'tag_descriptions_json'

_cached_text = None
_cached_tags_to_descriptions = {}

def _CleanTag( tag: str ) -> str:
    
    try:
        
        return HydrusTags.CleanTag( tag )
        
    except Exception:
        
        return ''
        
    

def GetAll() -> dict[ str, str ]:
    """
    Returns a copy of all the descriptions, { tag : description }.
    """
    
    global _cached_text
    global _cached_tags_to_descriptions
    
    try:
        
        text = CG.client_controller.new_options.GetString( OPTION_NAME )
        
    except Exception:
        
        return {}
        
    
    if text != _cached_text:
        
        try:
            
            loaded = json.loads( text ) if text != '' else {}
            
            if not isinstance( loaded, dict ):
                
                loaded = {}
                
            
            _cached_tags_to_descriptions = { str( tag ) : str( description ) for ( tag, description ) in loaded.items() if str( description ).strip() != '' }
            
        except Exception:
            
            _cached_tags_to_descriptions = {}
            
        
        _cached_text = text
        
    
    return dict( _cached_tags_to_descriptions )
    

def GetDescription( tag: str | None ) -> str | None:
    """
    The description for this tag, or None if there isn't one.
    """
    
    if tag is None:
        
        return None
        
    
    return GetAll().get( tag, None )
    

def SetAll( tags_to_descriptions: dict[ str, str ] ):
    """
    Replaces all the descriptions and saves them. Blank descriptions and unusable tags are dropped.
    """
    
    cleaned = {}
    
    for ( tag, description ) in tags_to_descriptions.items():
        
        tag = _CleanTag( tag )
        description = description.strip()
        
        if tag != '' and description != '':
            
            cleaned[ tag ] = description
            
        
    
    new_options = CG.client_controller.new_options
    
    new_options.SetString( OPTION_NAME, json.dumps( cleaned, sort_keys = True ) )
    
    CG.client_controller.WriteSynchronous( 'serialisable', new_options )
    
