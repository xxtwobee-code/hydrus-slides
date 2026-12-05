"""
Personal edit: the dialog under the main tags menu for writing a description on a tag, one tag at a time.
"""

from qtpy import QtCore as QC
from qtpy import QtWidgets as QW

from hydrus.core import HydrusTags

from hydrus.client import ClientConstants as CC
from hydrus.client import ClientTagDescriptions
from hydrus.client.gui import ClientGUIFunctions
from hydrus.client.gui import ClientGUITopLevelWindowsPanels
from hydrus.client.gui import QtPorting as QP
from hydrus.client.gui.panels import ClientGUIScrolledPanels
from hydrus.client.gui.widgets import ClientGUICommon

def ManageTagDescriptions( win: QW.QWidget, initial_tag: str | None = None ):
    
    with ClientGUITopLevelWindowsPanels.DialogEdit( win, 'tag descriptions' ) as dlg:
        
        panel = EditTagDescriptionsPanel( dlg, ClientTagDescriptions.GetAll(), initial_tag = initial_tag )
        
        dlg.SetPanel( panel )
        
        if dlg.exec() == QW.QDialog.DialogCode.Accepted:
            
            ClientTagDescriptions.SetAll( panel.GetValue() )
            
        
    

class EditTagDescriptionsPanel( ClientGUIScrolledPanels.EditPanel ):
    
    def __init__( self, parent: QW.QWidget, tags_to_descriptions: dict[ str, str ], initial_tag: str | None = None ):
        
        super().__init__( parent )
        
        self._tags_to_descriptions = dict( tags_to_descriptions )
        
        intro = 'Write what a tag means or does. Pick a tag from the list to edit it, or type a new tag, write the description, and press set. Hover a tag in a tag list to see its description, but only when that one tag is selected. Press OK to save everything.'
        
        self._intro = ClientGUICommon.BetterStaticText( self, intro )
        self._intro.setWordWrap( True )
        
        self._tags_list = QW.QListWidget( self )
        
        ( min_width, min_height ) = ClientGUIFunctions.ConvertTextToPixels( self._tags_list, ( 60, 10 ) )
        
        self._tags_list.setMinimumSize( min_width, min_height )
        
        self._tag_input = QW.QLineEdit( self )
        self._tag_input.setPlaceholderText( 'tag, e.g. character:samus aran' )
        
        self._description_input = QW.QPlainTextEdit( self )
        self._description_input.setPlaceholderText( 'what this tag means or does' )
        
        ( min_width, min_height ) = ClientGUIFunctions.ConvertTextToPixels( self._description_input, ( 60, 6 ) )
        
        self._description_input.setMinimumSize( min_width, min_height )
        
        self._set_button = ClientGUICommon.BetterButton( self, 'set description for this tag', self._Set )
        self._remove_button = ClientGUICommon.BetterButton( self, 'remove this tag\'s description', self._Remove )
        
        #
        
        button_hbox = QP.HBoxLayout()
        
        QP.AddToLayout( button_hbox, self._set_button, CC.FLAGS_CENTER_PERPENDICULAR )
        QP.AddToLayout( button_hbox, self._remove_button, CC.FLAGS_CENTER_PERPENDICULAR )
        
        vbox = QP.VBoxLayout()
        
        QP.AddToLayout( vbox, self._intro, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._tags_list, CC.FLAGS_EXPAND_BOTH_WAYS )
        QP.AddToLayout( vbox, self._tag_input, CC.FLAGS_EXPAND_PERPENDICULAR )
        QP.AddToLayout( vbox, self._description_input, CC.FLAGS_EXPAND_BOTH_WAYS )
        QP.AddToLayout( vbox, button_hbox, CC.FLAGS_ON_RIGHT )
        
        self.widget().setLayout( vbox )
        
        #
        
        self._RefreshList()
        
        self._tags_list.currentItemChanged.connect( self._CurrentItemChanged )
        
        if initial_tag is not None:
            
            self._LoadTag( initial_tag )
            
        
        self._tag_input.setFocus()
        
    
    def _CleanTag( self, tag: str ) -> str:
        
        try:
            
            return HydrusTags.CleanTag( tag )
            
        except Exception:
            
            return ''
            
        
    
    def _CurrentItemChanged( self, current, previous ):
        
        if current is None:
            
            return
            
        
        self._LoadTag( current.text() )
        
    
    def _LoadTag( self, tag: str ):
        
        tag = self._CleanTag( tag )
        
        self._tag_input.setText( tag )
        self._description_input.setPlainText( self._tags_to_descriptions.get( tag, '' ) )
        
    
    def _RefreshList( self, select_tag: str | None = None ):
        
        self._tags_list.blockSignals( True )
        
        self._tags_list.clear()
        
        for tag in sorted( self._tags_to_descriptions.keys() ):
            
            self._tags_list.addItem( tag )
            
            if tag == select_tag:
                
                self._tags_list.setCurrentRow( self._tags_list.count() - 1 )
                
            
        
        self._tags_list.blockSignals( False )
        
    
    def _ApplyPendingEdit( self ) -> str | None:
        
        # writes what is in the tag and description boxes into the working data. returns the tag it applied, if any
        
        tag = self._CleanTag( self._tag_input.text() )
        
        if tag == '':
            
            return None
            
        
        description = self._description_input.toPlainText().strip()
        
        if description == '':
            
            if tag in self._tags_to_descriptions:
                
                del self._tags_to_descriptions[ tag ]
                
            
            return None
            
        
        self._tags_to_descriptions[ tag ] = description
        
        return tag
        
    
    def _Remove( self ):
        
        tag = self._CleanTag( self._tag_input.text() )
        
        if tag in self._tags_to_descriptions:
            
            del self._tags_to_descriptions[ tag ]
            
        
        self._tag_input.clear()
        self._description_input.clear()
        
        self._RefreshList()
        
    
    def _Set( self ):
        
        applied_tag = self._ApplyPendingEdit()
        
        self._RefreshList( select_tag = applied_tag )
        
    
    def GetValue( self ) -> dict[ str, str ]:
        
        # so a description you wrote but forgot to press 'set' on is not lost when you press OK
        self._ApplyPendingEdit()
        
        return dict( self._tags_to_descriptions )
        
    
