<Global.Microsoft.VisualBasic.CompilerServices.DesignerGenerated()> _
Partial Class TeensyControl
    Inherits System.Windows.Forms.Form

    'Form overrides dispose to clean up the component list.
    <System.Diagnostics.DebuggerNonUserCode()> _
    Protected Overrides Sub Dispose(ByVal disposing As Boolean)
        Try
            If disposing AndAlso components IsNot Nothing Then
                components.Dispose()
            End If
        Finally
            MyBase.Dispose(disposing)
        End Try
    End Sub

    'Required by the Windows Form Designer
    Private components As System.ComponentModel.IContainer

    'NOTE: The following procedure is required by the Windows Form Designer
    'It can be modified using the Windows Form Designer.  
    'Do not modify it using the code editor.
    <System.Diagnostics.DebuggerStepThrough()> _
    Private Sub InitializeComponent()
        Me.components = New System.ComponentModel.Container()
        Dim ChartArea2 As System.Windows.Forms.DataVisualization.Charting.ChartArea = New System.Windows.Forms.DataVisualization.Charting.ChartArea()
        Dim Legend2 As System.Windows.Forms.DataVisualization.Charting.Legend = New System.Windows.Forms.DataVisualization.Charting.Legend()
        Dim Series2 As System.Windows.Forms.DataVisualization.Charting.Series = New System.Windows.Forms.DataVisualization.Charting.Series()
        Me.txtSendData = New System.Windows.Forms.TextBox()
        Me.txtSerialText = New System.Windows.Forms.TextBox()
        Me.txtPort = New System.Windows.Forms.ListBox()
        Me.btnSend = New System.Windows.Forms.Button()
        Me.btnRefreshPorts = New System.Windows.Forms.Button()
        Me.btnClear = New System.Windows.Forms.Button()
        Me.btnExit = New System.Windows.Forms.Button()
        Me.startTeesnyButton = New System.Windows.Forms.Button()
        Me.Timer2 = New System.Windows.Forms.Timer(Me.components)
        Me.setTempText = New System.Windows.Forms.TextBox()
        Me.Label1 = New System.Windows.Forms.Label()
        Me.setTempButton = New System.Windows.Forms.Button()
        Me.dataIntervalText = New System.Windows.Forms.TextBox()
        Me.Label2 = New System.Windows.Forms.Label()
        Me.parTextBox = New System.Windows.Forms.TextBox()
        Me.parSetBotton = New System.Windows.Forms.Button()
        Me.currentParLabel = New System.Windows.Forms.Label()
        Me.currentTemperatureLabel = New System.Windows.Forms.Label()
        Me.Label3 = New System.Windows.Forms.Label()
        Me.heat_cool_indicator = New System.Windows.Forms.ProgressBar()
        Me.cooling_status = New System.Windows.Forms.ProgressBar()
        Me.Chart1 = New System.Windows.Forms.DataVisualization.Charting.Chart()
        CType(Me.Chart1, System.ComponentModel.ISupportInitialize).BeginInit()
        Me.SuspendLayout()
        '
        'txtSendData
        '
        Me.txtSendData.Location = New System.Drawing.Point(43, 12)
        Me.txtSendData.Name = "txtSendData"
        Me.txtSendData.Size = New System.Drawing.Size(87, 20)
        Me.txtSendData.TabIndex = 0
        '
        'txtSerialText
        '
        Me.txtSerialText.Location = New System.Drawing.Point(43, 47)
        Me.txtSerialText.Multiline = True
        Me.txtSerialText.Name = "txtSerialText"
        Me.txtSerialText.Size = New System.Drawing.Size(150, 128)
        Me.txtSerialText.TabIndex = 1
        '
        'txtPort
        '
        Me.txtPort.FormattingEnabled = True
        Me.txtPort.Location = New System.Drawing.Point(23, 215)
        Me.txtPort.Name = "txtPort"
        Me.txtPort.Size = New System.Drawing.Size(107, 82)
        Me.txtPort.TabIndex = 2
        '
        'btnSend
        '
        Me.btnSend.Location = New System.Drawing.Point(136, 13)
        Me.btnSend.Name = "btnSend"
        Me.btnSend.Size = New System.Drawing.Size(57, 19)
        Me.btnSend.TabIndex = 3
        Me.btnSend.Text = "Button1"
        Me.btnSend.UseVisualStyleBackColor = True
        '
        'btnRefreshPorts
        '
        Me.btnRefreshPorts.Location = New System.Drawing.Point(140, 215)
        Me.btnRefreshPorts.Name = "btnRefreshPorts"
        Me.btnRefreshPorts.Size = New System.Drawing.Size(62, 47)
        Me.btnRefreshPorts.TabIndex = 4
        Me.btnRefreshPorts.Text = "refresh"
        Me.btnRefreshPorts.UseVisualStyleBackColor = True
        '
        'btnClear
        '
        Me.btnClear.Location = New System.Drawing.Point(43, 182)
        Me.btnClear.Name = "btnClear"
        Me.btnClear.Size = New System.Drawing.Size(123, 27)
        Me.btnClear.TabIndex = 5
        Me.btnClear.Text = "clear"
        Me.btnClear.UseVisualStyleBackColor = True
        '
        'btnExit
        '
        Me.btnExit.Location = New System.Drawing.Point(759, 446)
        Me.btnExit.Name = "btnExit"
        Me.btnExit.Size = New System.Drawing.Size(85, 30)
        Me.btnExit.TabIndex = 6
        Me.btnExit.Text = "exit"
        Me.btnExit.UseVisualStyleBackColor = True
        Me.btnExit.Visible = False
        '
        'startTeesnyButton
        '
        Me.startTeesnyButton.Location = New System.Drawing.Point(43, 319)
        Me.startTeesnyButton.Name = "startTeesnyButton"
        Me.startTeesnyButton.Size = New System.Drawing.Size(104, 29)
        Me.startTeesnyButton.TabIndex = 8
        Me.startTeesnyButton.Text = "Click to Start"
        Me.startTeesnyButton.UseVisualStyleBackColor = True
        '
        'Timer2
        '
        Me.Timer2.Interval = 1000
        '
        'setTempText
        '
        Me.setTempText.Font = New System.Drawing.Font("Microsoft Sans Serif", 12.0!, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, CType(0, Byte))
        Me.setTempText.Location = New System.Drawing.Point(358, 3)
        Me.setTempText.Name = "setTempText"
        Me.setTempText.Size = New System.Drawing.Size(57, 26)
        Me.setTempText.TabIndex = 9
        Me.setTempText.Text = "23.0"
        Me.setTempText.TextAlign = System.Windows.Forms.HorizontalAlignment.Right
        '
        'Label1
        '
        Me.Label1.AutoSize = True
        Me.Label1.Font = New System.Drawing.Font("Microsoft Sans Serif", 12.0!, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, CType(0, Byte))
        Me.Label1.Location = New System.Drawing.Point(230, 9)
        Me.Label1.Name = "Label1"
        Me.Label1.Size = New System.Drawing.Size(122, 20)
        Me.Label1.TabIndex = 10
        Me.Label1.Text = "set temperature"
        '
        'setTempButton
        '
        Me.setTempButton.Font = New System.Drawing.Font("Microsoft Sans Serif", 12.0!, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, CType(0, Byte))
        Me.setTempButton.Location = New System.Drawing.Point(426, 12)
        Me.setTempButton.Name = "setTempButton"
        Me.setTempButton.Size = New System.Drawing.Size(70, 37)
        Me.setTempButton.TabIndex = 11
        Me.setTempButton.Text = "set T"
        Me.setTempButton.UseVisualStyleBackColor = True
        '
        'dataIntervalText
        '
        Me.dataIntervalText.Font = New System.Drawing.Font("Microsoft Sans Serif", 12.0!, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, CType(0, Byte))
        Me.dataIntervalText.Location = New System.Drawing.Point(358, 40)
        Me.dataIntervalText.Name = "dataIntervalText"
        Me.dataIntervalText.Size = New System.Drawing.Size(62, 26)
        Me.dataIntervalText.TabIndex = 12
        Me.dataIntervalText.Text = "1000"
        Me.dataIntervalText.TextAlign = System.Windows.Forms.HorizontalAlignment.Right
        '
        'Label2
        '
        Me.Label2.AutoSize = True
        Me.Label2.Font = New System.Drawing.Font("Microsoft Sans Serif", 12.0!, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, CType(0, Byte))
        Me.Label2.Location = New System.Drawing.Point(244, 40)
        Me.Label2.Name = "Label2"
        Me.Label2.Size = New System.Drawing.Size(94, 20)
        Me.Label2.TabIndex = 13
        Me.Label2.Text = "interval (ms)"
        '
        'parTextBox
        '
        Me.parTextBox.Font = New System.Drawing.Font("Microsoft Sans Serif", 12.0!, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, CType(0, Byte))
        Me.parTextBox.Location = New System.Drawing.Point(687, 12)
        Me.parTextBox.Name = "parTextBox"
        Me.parTextBox.Size = New System.Drawing.Size(58, 26)
        Me.parTextBox.TabIndex = 14
        Me.parTextBox.Text = "0"
        Me.parTextBox.TextAlign = System.Windows.Forms.HorizontalAlignment.Right
        '
        'parSetBotton
        '
        Me.parSetBotton.Font = New System.Drawing.Font("Microsoft Sans Serif", 12.0!, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, CType(0, Byte))
        Me.parSetBotton.Location = New System.Drawing.Point(751, 3)
        Me.parSetBotton.Name = "parSetBotton"
        Me.parSetBotton.Size = New System.Drawing.Size(82, 39)
        Me.parSetBotton.TabIndex = 16
        Me.parSetBotton.Text = "set PAR"
        Me.parSetBotton.UseVisualStyleBackColor = True
        '
        'currentParLabel
        '
        Me.currentParLabel.AutoSize = True
        Me.currentParLabel.Location = New System.Drawing.Point(667, 45)
        Me.currentParLabel.Name = "currentParLabel"
        Me.currentParLabel.Size = New System.Drawing.Size(103, 13)
        Me.currentParLabel.TabIndex = 17
        Me.currentParLabel.Text = "Current PAR setting:"
        '
        'currentTemperatureLabel
        '
        Me.currentTemperatureLabel.AutoSize = True
        Me.currentTemperatureLabel.Font = New System.Drawing.Font("Microsoft Sans Serif", 15.75!, System.Drawing.FontStyle.Regular, System.Drawing.GraphicsUnit.Point, CType(0, Byte))
        Me.currentTemperatureLabel.Location = New System.Drawing.Point(576, 24)
        Me.currentTemperatureLabel.Name = "currentTemperatureLabel"
        Me.currentTemperatureLabel.Size = New System.Drawing.Size(54, 25)
        Me.currentTemperatureLabel.TabIndex = 18
        Me.currentTemperatureLabel.Text = "23.0"
        '
        'Label3
        '
        Me.Label3.AutoSize = True
        Me.Label3.Location = New System.Drawing.Point(528, 33)
        Me.Label3.Name = "Label3"
        Me.Label3.Size = New System.Drawing.Size(42, 13)
        Me.Label3.TabIndex = 19
        Me.Label3.Text = "now at:"
        '
        'heat_cool_indicator
        '
        Me.heat_cool_indicator.BackColor = System.Drawing.Color.FromArgb(CType(CType(192, Byte), Integer), CType(CType(0, Byte), Integer), CType(CType(0, Byte), Integer))
        Me.heat_cool_indicator.ForeColor = System.Drawing.Color.Red
        Me.heat_cool_indicator.Location = New System.Drawing.Point(453, 99)
        Me.heat_cool_indicator.Maximum = 1
        Me.heat_cool_indicator.Name = "heat_cool_indicator"
        Me.heat_cool_indicator.Size = New System.Drawing.Size(74, 26)
        Me.heat_cool_indicator.TabIndex = 20
        '
        'cooling_status
        '
        Me.cooling_status.ForeColor = System.Drawing.SystemColors.HotTrack
        Me.cooling_status.Location = New System.Drawing.Point(352, 99)
        Me.cooling_status.Maximum = 1
        Me.cooling_status.Name = "cooling_status"
        Me.cooling_status.RightToLeft = System.Windows.Forms.RightToLeft.Yes
        Me.cooling_status.Size = New System.Drawing.Size(74, 26)
        Me.cooling_status.TabIndex = 21
        '
        'Chart1
        '
        ChartArea2.Name = "ChartArea1"
        Me.Chart1.ChartAreas.Add(ChartArea2)
        Legend2.Name = "Legend1"
        Me.Chart1.Legends.Add(Legend2)
        Me.Chart1.Location = New System.Drawing.Point(251, 131)
        Me.Chart1.Name = "Chart1"
        Series2.ChartArea = "ChartArea1"
        Series2.Legend = "Legend1"
        Series2.Name = "Series1"
        Me.Chart1.Series.Add(Series2)
        Me.Chart1.Size = New System.Drawing.Size(566, 310)
        Me.Chart1.TabIndex = 22
        Me.Chart1.Text = "Chart1"
        '
        'TeensyControl
        '
        Me.AutoScaleDimensions = New System.Drawing.SizeF(6.0!, 13.0!)
        Me.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font
        Me.ClientSize = New System.Drawing.Size(856, 520)
        Me.Controls.Add(Me.Chart1)
        Me.Controls.Add(Me.cooling_status)
        Me.Controls.Add(Me.heat_cool_indicator)
        Me.Controls.Add(Me.Label3)
        Me.Controls.Add(Me.currentTemperatureLabel)
        Me.Controls.Add(Me.currentParLabel)
        Me.Controls.Add(Me.parSetBotton)
        Me.Controls.Add(Me.parTextBox)
        Me.Controls.Add(Me.Label2)
        Me.Controls.Add(Me.dataIntervalText)
        Me.Controls.Add(Me.setTempButton)
        Me.Controls.Add(Me.Label1)
        Me.Controls.Add(Me.setTempText)
        Me.Controls.Add(Me.startTeesnyButton)
        Me.Controls.Add(Me.btnExit)
        Me.Controls.Add(Me.btnClear)
        Me.Controls.Add(Me.btnRefreshPorts)
        Me.Controls.Add(Me.btnSend)
        Me.Controls.Add(Me.txtPort)
        Me.Controls.Add(Me.txtSerialText)
        Me.Controls.Add(Me.txtSendData)
        Me.Name = "TeensyControl"
        Me.Text = "TeensyConrol"
        CType(Me.Chart1, System.ComponentModel.ISupportInitialize).EndInit()
        Me.ResumeLayout(False)
        Me.PerformLayout()

    End Sub

    Friend WithEvents txtSendData As System.Windows.Forms.TextBox
    Friend WithEvents txtSerialText As System.Windows.Forms.TextBox
    Friend WithEvents txtPort As System.Windows.Forms.ListBox
    Friend WithEvents btnSend As System.Windows.Forms.Button
    Friend WithEvents btnRefreshPorts As System.Windows.Forms.Button
    Friend WithEvents btnClear As System.Windows.Forms.Button
    Friend WithEvents btnExit As System.Windows.Forms.Button
    ' Friend WithEvents Chart1 As System.Windows.Forms.DataVisualization.Charting.Chart
    Friend WithEvents startTeesnyButton As System.Windows.Forms.Button
    Friend WithEvents Timer2 As System.Windows.Forms.Timer
    Friend WithEvents setTempText As System.Windows.Forms.TextBox
    Friend WithEvents Label1 As System.Windows.Forms.Label
    Friend WithEvents setTempButton As System.Windows.Forms.Button
    Friend WithEvents dataIntervalText As System.Windows.Forms.TextBox
    Friend WithEvents Label2 As System.Windows.Forms.Label
    Friend WithEvents parTextBox As System.Windows.Forms.TextBox
    Friend WithEvents parSetBotton As System.Windows.Forms.Button
    Friend WithEvents currentParLabel As System.Windows.Forms.Label
    Friend WithEvents currentTemperatureLabel As System.Windows.Forms.Label
    Friend WithEvents Label3 As System.Windows.Forms.Label
    Friend WithEvents heat_cool_indicator As System.Windows.Forms.ProgressBar
    Friend WithEvents cooling_status As System.Windows.Forms.ProgressBar
    Friend WithEvents Chart1 As System.Windows.Forms.DataVisualization.Charting.Chart
    'Friend WithEvents Chart1 As System.Windows.Forms.DataVisualization.Charting.Chart
End Class
